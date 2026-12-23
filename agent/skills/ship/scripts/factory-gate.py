#!/usr/bin/env python3
"""factory-gate — machine checks for the Software Factory workflow.

Subcommands:
  tier [--declared T]   audit diff signals; compare with the declared tier
  record PHASE [...]    append a commit-bound phase entry to this branch's ledger
  ship                  full pre-PR gate
  dora [--weeks N] [--json] [--record]
                        DORA five-key workflow metrics (read-only)

Design rule, learned the hard way: **the gate fails closed.** Any
condition the gate cannot judge (no baseline, no linter, no tests, a
crashed tool, a timeout) is a *gap*: exit 2, reported, never a silent
pass. Gaps and blocks are never demoted to notes.

Ledger: ~/.pi/agent/plans/<repo>/ledger-<branch-slug>-<hash>.json. Each
entry is bound to the commit that was HEAD when it was recorded; ship
only accepts entries whose commit is an ancestor of the current HEAD,
on a clean tree — records go stale the moment code moves. The ledger is
a record, not DRM: it raises the bar from silently skipping a phase to
deliberately faking one, and staleness catches the lazy version of that.

Exit codes: 0 pass, 1 blocked (reasons printed), 2 cannot judge — report
the gap, do not ship silently.
"""

import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GATE_TIMEOUT = 600
LEDGER_ROOT = Path.home() / ".pi" / "agent" / "plans"

EXIT_PASS, EXIT_BLOCK, EXIT_GAP = 0, 1, 2
TIER_ORDER = {"trivial": 0, "standard": 1, "high-risk": 2}

# Path-level signals match file *basenames* with code extensions, so
# "docs/requirements-notes.md" and "sessions_readme.md" do not trip them.
HIGH_RISK_BASENAME = re.compile(
    r"(migrat|alembic|auth|login|session|payment|billing|checkout|credential)"
    r"[a-z0-9_]*\.(py|js|ts|tsx|rb|go|rs|java|sql)$",
    re.IGNORECASE,
)
DEPS_BASENAMES = (
    "pyproject.toml", "package.json", "poetry.lock", "yarn.lock",
    "Pipfile", "go.mod", "Cargo.toml", "Pipfile.lock", "Gemfile",
)
# Line-level signals must be credential-shaped, not bare word mentions —
# "Session Summary" in a log line is not auth code, and LLM repos say
# "token" about everything.
HIGH_RISK_LINE = re.compile(
    r"""(password|passwd|api[_-]?key|secret)\s*[:=]\s*['"][^'"]+['"]"""
    r"|-----BEGIN|authorization\s*:|sk_live_|rk_live_",
    re.IGNORECASE,
)
CODE_EXT = (".py", ".js", ".ts", ".tsx", ".rb", ".go", ".rs", ".java")
ARTIFACT_NAMES = {"plan.md"}
ARTIFACT_SEGMENTS = {"plans"}
SECRET_RES = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"sk-(proj-)?[A-Za-z0-9_-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{22,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"sk_live_[A-Za-z0-9]{20,}"),
    re.compile(r"rk_live_[A-Za-z0-9]{20,}"),
    re.compile(r"eyJhbGciOi[A-Za-z0-9_-]{20,}"),  # JWT header prefix
    re.compile(r"(postgres(ql)?|mysql|mongodb(\+srv)?)://[^\s'\"]+:[^\s'\"]+@"),
]
RUFF_LINE = re.compile(r"^(.*?):\d+:\d+: ([A-Z]+\d+) ")


def sh(*args, timeout=None):
    """Run a command; missing binaries, timeouts, and decode errors all
    map to a distinct 'cannot judge' returncode instead of a crash or a
    false clean."""
    try:
        return subprocess.run(
            args, capture_output=True, text=True, errors="replace",
            timeout=timeout or GATE_TIMEOUT,
        )
    except FileNotFoundError:
        return subprocess.CompletedProcess(args, 124, "", "binary not found: %s" % args[0])
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timed out")
    except (UnicodeDecodeError, OSError) as e:
        return subprocess.CompletedProcess(args, 124, "", str(e))


# ---------------------------------------------------------------- repo state

def repo_root():
    r = sh("git", "rev-parse", "--show-toplevel")
    return r.stdout.strip() if r.returncode == 0 else None


def current_branch():
    return sh("git", "branch", "--show-current").stdout.strip()


def head_commit():
    return sh("git", "rev-parse", "HEAD").stdout.strip() or None


def origin_main():
    ok = sh("git", "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main")
    return "origin/main" if ok.returncode == 0 else None


def is_ancestor(a, b):
    return bool(a and b) and sh("git", "merge-base", "--is-ancestor", a, b).returncode == 0


def changed_names(base):
    out = sh("git", "diff", "--name-only", base + "...HEAD").stdout.splitlines()
    return sorted({f.strip() for f in out if f.strip()})


def rename_map(base):
    """{new_path: old_path} for renames, so a moved file inherits its
    baseline instead of counting as 'new'."""
    out = sh("git", "diff", "--name-status", "--find-renames", base + "...HEAD").stdout
    mapping = {}
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].startswith("R"):
            mapping[parts[2].strip()] = parts[1].strip()
    return mapping


def added_lines(diff_text):
    for line in diff_text.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            yield line


# ------------------------------------------------------------------- ledger

def ledger_path(root, branch):
    slug = re.sub(r"[^A-Za-z0-9._-]", "_", branch)
    digest = hashlib.sha256(branch.encode()).hexdigest()[:8]
    return LEDGER_ROOT / Path(root).name / ("ledger-%s-%s.json" % (slug, digest))


def read_ledger(root, branch):
    p = ledger_path(root, branch)
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return []


def write_ledger(root, branch, entries):
    p = ledger_path(root, branch)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(entries, indent=2) + "\n")


def record(root, branch, phase, exit_code=None, value=None, note=None):
    entries = read_ledger(root, branch)
    entries.append({
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "commit": head_commit(),
        "phase": phase,
        "exit": exit_code,
        "value": value,
        "note": note,
    })
    write_ledger(root, branch, entries)
    print("recorded %s (commit=%s exit=%s value=%s)" % (
        phase, (head_commit() or "?")[:8], exit_code, value))


def valid_entries(entries, phase):
    """Entries for a phase whose commit is an ancestor of current HEAD."""
    head = head_commit()
    return [e for e in entries
            if e.get("phase") == phase
            and e.get("commit") and head and is_ancestor(e["commit"], head)]


# -------------------------------------------------------------- tier audit

def tier_signals(changed):
    """Suggest a tier from mechanical signals. A tripwire, not analysis:
    false positives are cheap (take the higher tier), false negatives are
    caught by the human reading the diff."""
    reasons, level = [], 0
    for f in changed:
        base = os.path.basename(f)
        if HIGH_RISK_BASENAME.search(base):
            level = 2
            reasons.append("sensitive file: %s" % f)
        elif base in DEPS_BASENAMES or (base.startswith("requirements") and base.endswith(".txt")):
            level = max(level, 1)
            reasons.append("dependencies touched: %s" % f)
    if level < 1 and any(f.endswith(CODE_EXT) for f in changed):
        level = 1
        reasons.append("code files changed: %d" % len(changed))
    if level < 1 and changed:
        reasons.append("docs/config only: %d files" % len(changed))
    for name, val in TIER_ORDER.items():
        if val == level:
            return name, reasons


def cmd_tier(args):
    root = repo_root()
    if not root:
        print("CANNOT JUDGE: not a git repository.")
        return EXIT_GAP
    os.chdir(root)
    base = origin_main()
    if not base:
        print("CANNOT JUDGE: no origin/main — no baseline to audit the tier against.")
        return EXIT_GAP
    suggested, reasons = tier_signals(changed_names(base))
    print("signals:")
    for r in reasons:
        print("  - " + r)
    print("suggested tier: " + suggested)
    if "--declared" in args:
        i = args.index("--declared")
        if i + 1 >= len(args):
            print("usage: tier --declared <trivial|standard|high-risk>")
            return EXIT_GAP
        declared = args[i + 1].lower()
        if declared not in TIER_ORDER:
            print("unknown tier: %s" % declared)
            return EXIT_GAP
        if TIER_ORDER[declared] < TIER_ORDER[suggested]:
            print("BLOCKED: declared '%s' but signals say '%s' — take the higher "
                  "tier or justify to the user." % (declared, suggested))
            return EXIT_BLOCK
        print("declared tier '%s' is consistent." % declared)
    return EXIT_PASS


# ------------------------------------------------------------ lint ratchet

def ruff_binary():
    return shutil.which("ruff")


def ruff_counts(paths):
    """{file: {rule: count}} from ruff's concise output. Uses default
    rules (--isolated) so working-tree and baseline runs are comparable;
    repo-config rules are NOT ratcheted — that limitation is reported,
    not hidden."""
    if not paths:
        return {}
    r = sh(ruff_binary(), "check", "--isolated", "--output-format", "concise", *paths)
    if r.returncode not in (0, 1):
        return None  # crash / unsupported flag — caller treats as a gap
    counts = {}
    for line in (r.stdout or "").splitlines():
        m = RUFF_LINE.match(line.strip())
        if m:
            counts.setdefault(m.group(1), {}).setdefault(m.group(2), 0)
            counts[m.group(1)][m.group(2)] += 1
    return counts


def ratchet(base):
    """Block only findings the change introduces. Renames inherit the
    old file's baseline; deletions are excluded; paying debt down is
    always allowed."""
    names = changed_names(base)
    py = [f for f in names if f.endswith(".py") and os.path.exists(f)]
    if not py:
        return [], [], "no Python files changed — ratchet skipped"
    if not ruff_binary():
        return [], ["ruff not installed — lint ratchet cannot run"], "gap"
    renames = rename_map(base)
    head = ruff_counts(py)
    if head is None:
        return [], ["ruff failed or unsupported version — ratchet cannot run"], "gap"
    before = {}
    tmp = Path(tempfile.mkdtemp(prefix="ratchet-"))
    try:
        for i, f in enumerate(py):
            old = renames.get(f, f)
            blob = sh("git", "show", "%s:%s" % (base, old))
            if blob.returncode != 0:
                continue  # genuinely new file — baseline is zero findings
            holder = tmp / str(i)
            holder.mkdir()
            copy = holder / os.path.basename(f)
            copy.write_text(blob.stdout)
            counts = ruff_counts([str(copy)])
            if counts is None:
                return [], ["ruff failed on baseline copy of %s" % f], "gap"
            before[f] = counts.get(str(copy), {})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    new = []
    for f in py:
        for rule, n in head.get(f, {}).items():
            delta = n - before.get(f, {}).get(rule, 0)
            if delta > 0:
                new.append("%s: +%d new %s findings" % (f, delta, rule))
    return new, [], "ratchet: %d py files vs %s (default rules only)" % (len(py), base)


# ------------------------------------------------------------------ ship

def cmd_ship(_args):
    root = repo_root()
    if not root:
        print("CANNOT JUDGE: not a git repository.")
        return EXIT_GAP
    os.chdir(root)  # CWD-relative checks are meaningless in a subdir

    problems, gaps, notes = [], [], []
    branch = current_branch()
    if branch in ("", "main", "master"):
        problems.append("on branch '%s' — cut a task branch first" % (branch or "detached HEAD"))
    else:
        notes.append("branch: " + branch)

    base = origin_main()
    if not base:
        gaps.append("no origin/main — no baseline; the committed diff cannot be judged")
    else:
        notes.append("diffing against %s" % base)
        if not is_ancestor(base, "HEAD"):
            problems.append("branch is not descended from %s — re-cut from it" % base)

    # A PR ships committed work; prove/verify records are only meaningful
    # against a tree that matches HEAD.
    if sh("git", "diff", "--cached").stdout.strip() or sh("git", "diff").stdout.strip():
        problems.append("uncommitted staged/unstaged changes — commit before shipping")

    if base:
        changed = changed_names(base)
        text = sh("git", "diff", base + "...HEAD").stdout
        notes.append("changed files: %d" % len(changed))

        # Workflow artifacts must not ship (any path depth)
        for f in changed:
            segs = [s.lower() for s in f.split("/")]
            if os.path.basename(f).lower() in ARTIFACT_NAMES or any(s in ARTIFACT_SEGMENTS for s in segs[:-1]):
                problems.append("workflow artifact in the diff: %s" % f)
        for line in sh("git", "status", "--porcelain").stdout.splitlines():
            if line.startswith("?? "):
                p = line[3:].strip().strip('"')
                low = p.lower()
                if os.path.basename(low) in ARTIFACT_NAMES or "plans/" in low:
                    notes.append("warning: untracked %s — do not 'git add -A'" % p)

        # Secrets on added lines — a tripwire list, not a scanner
        for line in added_lines(text):
            for rx in SECRET_RES:
                if rx.search(line):
                    problems.append("secret pattern %s in added line: %s..." % (rx.pattern, line[:24]))
                    break

        # Ledger: phases recorded, commit-bound, and current
        entries = read_ledger(root, branch)
        tier_e = valid_entries(entries, "tier")
        if not tier_e:
            problems.append("ledger: no current tier record — classify out loud first")
        else:
            tier_value = str(tier_e[-1].get("value")).lower()
            notes.append("ledger tier: %s" % tier_value)
            for phase in ("prove", "verify"):
                valid = valid_entries(entries, phase)
                if not valid:
                    problems.append("ledger: %s not recorded at or before HEAD — ship checks the ledger, not memory" % phase)
                elif valid[-1].get("exit") != 0:
                    problems.append("ledger: %s recorded exit %s" % (phase, valid[-1].get("exit")))
            if tier_value == "high-risk":
                verifies = valid_entries(entries, "verify")
                if len(verifies) < 2:
                    problems.append("high-risk tier demands at least 2 verify passes — ledger has %d" % len(verifies))
                if not valid_entries(entries, "scan"):
                    problems.append("high-risk tier demands a dependency/secret scan — record phase 'scan'")
            suggested, reasons = tier_signals(changed)
            if TIER_ORDER.get(suggested, 0) > TIER_ORDER.get(tier_value, 0):
                problems.append("tier drift: recorded '%s' but signals say '%s' (%s)" % (
                    tier_value, suggested, "; ".join(reasons[:2])))

        # Fresh gates — memory does not count
        py_files = [f for f in changed if f.endswith(".py")]
        has_tests = (Path("tests").is_dir() or Path("conftest.py").exists()
                     or Path("pytest.ini").exists() or glob.glob("test_*.py"))
        if py_files:
            if not has_tests:
                gaps.append("Python changed but no tests detected — prove requires a test gate; propose one")
            else:
                r = sh(sys.executable, "-m", "pytest", "-q")
                notes.append("pytest: exit %d (interpreter %s)" % (r.returncode, sys.executable))
                if r.returncode == 5:
                    gaps.append("pytest collected no tests — cannot judge")
                elif r.returncode != 0:
                    tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or ["(no output)"]
                    problems.append("pytest red — " + tail[0])

        new, ratchet_gaps, note = ratchet(base)
        notes.append(note)
        problems.extend("ratchet: " + n for n in new)
        gaps.extend(ratchet_gaps)

    print("\n".join("  note: " + n for n in notes))
    if gaps:
        print("\n".join("GAP: " + g for g in gaps))
        print("\nCANNOT JUDGE — report these gaps; do not ship silently.")
        return EXIT_GAP
    if problems:
        print("\n".join("BLOCKED: " + p for p in problems))
        print("\nA red gate is deliberate. Fix forward, or surface the exact "
              "findings in the PR body and let the human decide.")
        return EXIT_BLOCK
    print("PASS: branch, artifacts, secrets, ledger, tier, fresh gates, and "
          "lint ratchet are all clean.")
    return EXIT_PASS


def cmd_record(args):
    root = repo_root()
    if not root:
        print("CANNOT JUDGE: not a git repository.")
        return EXIT_GAP
    if not args:
        print("usage: factory-gate.py record PHASE [--exit N] [--value V] [--note ...]")
        return EXIT_GAP
    phase = args[0]
    rest = args[1:]

    def opt(name):
        if name not in rest:
            return None
        i = rest.index(name)
        if i + 1 >= len(rest):
            print("usage: %s needs a value" % name)
            sys.exit(EXIT_GAP)
        return rest[i + 1]

    try:
        exit_code = int(opt("--exit")) if opt("--exit") is not None else None
    except ValueError:
        print("usage: --exit needs an integer")
        return EXIT_GAP
    record(root, current_branch(), phase, exit_code=exit_code,
           value=opt("--value"), note=opt("--note"))
    return EXIT_PASS


def cmd_dora(args):
    try:
        import dora  # sibling module; the script dir is on sys.path
    except ImportError:
        print("CANNOT JUDGE: dora.py missing next to factory-gate.py")
        return EXIT_GAP
    return dora.main(args)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return EXIT_GAP  # a gate invoked wrong must not report success
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd in ("-h", "--help"):
        print(__doc__)
        return EXIT_PASS
    if cmd == "tier":
        return cmd_tier(args)
    if cmd == "record":
        return cmd_record(args)
    if cmd == "ship":
        return cmd_ship(args)
    if cmd == "dora":
        return cmd_dora(args)
    print("unknown subcommand: %s" % cmd)
    print(__doc__)
    return EXIT_GAP


if __name__ == "__main__":
    sys.exit(main())
