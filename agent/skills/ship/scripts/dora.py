#!/usr/bin/env python3
"""dora — DORA five-key metrics for the Software Factory workflow.

Runs standalone or as a factory-gate subcommand. A read-only report
over data the factory already produces: git trunk history and the
phase ledgers under ~/.pi/agent/plans/<repo>/ledger-*.json.

The five keys:
  deployment frequency     commits on trunk per week (git)
  lead time for changes    median branch-ledger pipeline duration,
                           first entry to last (ledger proxy)
  change failure rate      trunk commits followed within 14 days by
                           a revert of them or a fix-commit touching
                           their files (git; strict default)
  failed deployment        median time from a failed recorded phase
  recovery time            to the next pass of the same phase (ledger)
  reliability              share of prove/verify entries with exit 0

Honesty rules (same as the gate): never silently zero. Missing
ledgers, unmeasurable keys, and empty windows are printed as gaps.
Exit codes: 0 report produced, 2 cannot judge (not a repo, or no
trunk commits in the window). A report never blocks.

Ledger root: ~/.pi/agent/plans, overridable via FACTORY_LEDGER_ROOT
(for tests). --record appends a phase="dora" entry to this branch's
ledger — the only write, and only on request. Trunk resolution:
origin/main, then main, master, then the current branch (reported).
Known limitations, reported not hidden: solo direct-to-main history
counts every trunk commit as a deployment; merge commits contribute
no file set to diff-tree; lead time is pipeline duration, not
idea-to-prod.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

EXIT_PASS, EXIT_GAP = 0, 2
FIX_WINDOW = timedelta(days=14)
LEDGER_ROOT = Path(os.environ.get(
    "FACTORY_LEDGER_ROOT", str(Path.home() / ".pi" / "agent" / "plans")))
REVERT_RE = re.compile(r"revert", re.IGNORECASE)
FIX_RE = re.compile(r"^(fix|bugfix)([(\s:.]|$)|fixes\s+#", re.IGNORECASE)
TS_FMT = "%Y-%m-%dT%H:%M:%S"


def sh(*args):
    try:
        return subprocess.run(args, check=False, capture_output=True,
                              text=True, errors="replace", timeout=120)
    except (FileNotFoundError, OSError) as e:
        return subprocess.CompletedProcess(args, 124, "", str(e))


def repo_root():
    r = sh("git", "rev-parse", "--show-toplevel")
    return r.stdout.strip() if r.returncode == 0 else None


def now_utc():
    return datetime.now(UTC).replace(tzinfo=None)


def parse_ts(s):
    """Naive-UTC datetime from ISO strings; None if unparseable."""
    try:
        dt = datetime.fromisoformat(str(s).strip())
    except (ValueError, TypeError):
        return None
    if dt.tzinfo is not None:
        dt = dt.astimezone(UTC).replace(tzinfo=None)
    return dt


def resolve_trunk():
    for ref in ("origin/main", "main", "master"):
        if sh("git", "rev-parse", "--verify", "--quiet", ref).returncode == 0:
            return ref, ref
    cur = sh("git", "branch", "--show-current").stdout.strip()
    if cur and sh("git", "rev-parse", "--verify", "--quiet", cur).returncode == 0:
        return cur + " (current branch — no main found)", cur
    return None, None


def trunk_commits(ref, since_dt):
    """Commits that landed on trunk since since_dt, newest first.
    --first-parent: the landing sequence, not the branch history."""
    out = sh("git", "log", ref, "--first-parent",
             "--since", since_dt.strftime(TS_FMT),
             "--format=%H%x1f%cI%x1f%B%x1e").stdout
    commits = []
    for rec in out.split("\x1e"):
        parts = rec.split("\x1f", 2)
        if len(parts) != 3:
            continue
        sha, iso, body = parts[0].strip(), parts[1].strip(), parts[2]
        ts = parse_ts(iso)
        if sha and ts and ts >= since_dt:
            commits.append({"sha": sha, "ts": ts,
                            "subject": body.splitlines()[0] if body.strip() else "",
                            "body": body})
    return commits


_FILES = {}


def files_of(sha):
    if sha not in _FILES:
        out = sh("git", "diff-tree", "--root", "--no-commit-id",
                 "--name-only", "-r", sha).stdout
        _FILES[sha] = frozenset(f for f in out.splitlines() if f.strip())
    return _FILES[sha]


def is_revert_of(later, target):
    if not (REVERT_RE.search(later["subject"])
            or "this reverts commit" in later["body"].lower()):
        return False
    return (target["sha"] in later["body"]
            or later["subject"] == 'Revert "{}"'.format(target["subject"]))


def is_fix_of(later, target):
    if not FIX_RE.search(later["subject"]):
        return False
    return bool(files_of(later["sha"]) & files_of(target["sha"]))


def failure_analysis(commits):
    """(reverted, fixed) sha lists. commits newest-first, timestamps
    non-increasing down the list; a commit fails if a newer commit
    within 14 days reverts it or fixes files it touched."""
    reverted, fixed = [], []
    for i, c in enumerate(commits):
        for j in range(i - 1, -1, -1):  # toward newer, deltas grow
            d = commits[j]
            delta = (d["ts"] - c["ts"]).total_seconds()
            if delta <= 0:
                continue
            if delta > FIX_WINDOW.total_seconds():
                break
            if is_revert_of(d, c) and c["sha"] not in reverted:
                reverted.append(c["sha"])
            if is_fix_of(d, c) and c["sha"] not in fixed:
                fixed.append(c["sha"])
    return reverted, fixed


def load_ledgers(repo_name):
    d = LEDGER_ROOT / repo_name
    if not d.is_dir():
        return []
    out = []
    for p in sorted(d.glob("ledger-*.json")):
        try:
            entries = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(entries, list) and entries:
            out.append((p.name, entries))
    return out


def ledger_metrics(ledgers, since_dt, now_dt):
    """Durations, recovery times, reliability — only from ledgers with
    activity inside the window."""
    durations, recoveries = [], []
    judged = passed = active = 0
    for _name, entries in ledgers:
        rows = []
        for e in entries:
            t = parse_ts(e.get("ts", ""))
            if t is not None:
                rows.append((t, e))
        if not rows or not any(since_dt <= t <= now_dt for t, _e in rows):
            continue
        active += 1
        rows.sort(key=lambda r: r[0])
        durations.append(rows[-1][0] - rows[0][0])
        open_fail = {}
        for t, e in rows:
            phase, ex = e.get("phase"), e.get("exit")
            if not phase:
                continue
            ok = str(ex) == "0"
            failed = ex is not None and not ok
            if ok and phase in open_fail:
                recoveries.append(t - open_fail.pop(phase))
            elif failed and phase not in open_fail:
                open_fail[phase] = t
            if phase in ("prove", "verify") and ex is not None:
                judged += 1
                if ok:
                    passed += 1
    return {"active": active, "durations": durations,
            "recoveries": recoveries, "judged": judged, "passed": passed}


def median_secs(deltas):
    if not deltas:
        return None
    secs = sorted(d.total_seconds() for d in deltas)
    n = len(secs)
    return secs[n // 2] if n % 2 else (secs[n // 2 - 1] + secs[n // 2]) / 2


def fmt_secs(s):
    if s is None:
        return "n/a"
    if s < 60:
        return f"{int(s)}s"
    if s < 5400:
        return f"{round(s / 60)}m"
    if s < 48 * 3600:
        return f"{s / 3600:.1f}h"
    return f"{s / 86400:.1f}d"


def build_report(weeks, now_dt):
    """(report dict, gaps) — or (None, reasons) when it cannot judge."""
    root = repo_root()
    if not root:
        return None, ["not a git repository"]
    os.chdir(root)
    label, ref = resolve_trunk()
    if not ref:
        return None, ["no trunk ref resolves (origin/main, main, master, current)"]
    since_dt = now_dt - timedelta(weeks=weeks)
    commits = trunk_commits(ref, since_dt)
    if not commits:
        return None, [(f"no commits on {ref} in the last {weeks} weeks — "
                       "nothing to measure")]
    reverted, fixed = failure_analysis(commits)
    failed = sorted(set(reverted) | set(fixed))
    ledgers = load_ledgers(Path(root).name)
    lm = ledger_metrics(ledgers, since_dt, now_dt)
    gaps = []
    if not ledgers:
        gaps.append("no ledger data for this repo — lead time and "
                    "recovery come from ledgers only")
    elif lm["active"] == 0:
        gaps.append("ledgers exist but none active in the window")
    if lm["judged"] == 0:
        gaps.append("no prove/verify entries in the window — reliability n/a")
    report = {
        "repo": Path(root).name,
        "trunk": label,
        "weeks": weeks,
        "window": [since_dt.strftime(TS_FMT), now_dt.strftime(TS_FMT)],
        "trunk_commits": len(commits),
        "deploys_per_week": round(len(commits) / float(weeks), 1),
        "reverted": len(reverted),
        "fixed": len(fixed),
        "failed": len(failed),
        "failure_rate": round(len(failed) / float(len(commits)), 3),
        "lead_time_median_s": median_secs(lm["durations"]),
        "recovery_median_s": median_secs(lm["recoveries"]),
        "active_ledgers": lm["active"],
        "reliability_judged": lm["judged"],
        "reliability_passed": lm["passed"],
        "reliability": round(lm["passed"] / float(lm["judged"]), 3) if lm["judged"] else None,
        "gaps": gaps,
    }
    return report, gaps


def print_report(rep):
    print(f"DORA report — repo {rep['repo']}, trunk {rep['trunk']}, "
          f"{rep['weeks']} weeks ({rep['window'][0]} -> {rep['window'][1]})")
    print(f"  deployment frequency   {rep['trunk_commits']} trunk commits "
          f"(~{rep['deploys_per_week']}/week)")
    print(f"  lead time (pipeline)   median {fmt_secs(rep['lead_time_median_s'])} "
          f"over {rep['active_ledgers']} active ledger(s)")
    rate = 100.0 * (rep["failure_rate"] or 0.0)
    print(f"  change failure rate    {rep['failed']}/{rep['trunk_commits']} "
          f"({rate:.1f}%) — {rep['reverted']} revert(s), {rep['fixed']} fix(es), "
          "14-day window")
    print(f"  recovery time          median {fmt_secs(rep['recovery_median_s'])} "
          "from ledger failures")
    if rep["reliability_judged"]:
        pct = 100.0 * rep["reliability"]
        print(f"  reliability            {rep['reliability_passed']}/"
              f"{rep['reliability_judged']} prove/verify entries green "
              f"({pct:.1f}%)")
    else:
        print("  reliability            n/a (no prove/verify entries in window)")
    for g in rep["gaps"]:
        print(f"  gap: {g}")


def record_dora(rep, note):
    """Append a phase='dora' entry to this branch's ledger (same path
    convention as factory-gate). The tool's only write."""
    root = repo_root()
    branch = sh("git", "branch", "--show-current").stdout.strip() or "detached"
    head = sh("git", "rev-parse", "HEAD").stdout.strip() or None
    slug = re.sub(r"[^A-Za-z0-9._-]", "_", branch)
    digest = hashlib.sha256(branch.encode()).hexdigest()[:8]
    p = LEDGER_ROOT / Path(root).name / f"ledger-{slug}-{digest}.json"
    try:
        entries = json.loads(p.read_text())
    except (OSError, ValueError):
        entries = []
    entries.append({
        "ts": time.strftime(TS_FMT),
        "commit": head,
        "phase": "dora",
        "exit": EXIT_PASS,
        "value": json.dumps({k: v for k, v in rep.items() if k != "gaps"},
                            sort_keys=True),
        "note": note or "read-only dora report",
    })
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(entries, indent=2) + "\n")
    print(f"recorded dora entry in {p.name}")


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    weeks, as_json, do_record, note = 4, False, False, None
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-h", "--help"):
            print(__doc__)
            return EXIT_PASS
        elif a == "--weeks":
            i += 1
            try:
                weeks = max(1, int(args[i]))
            except (ValueError, IndexError):
                print("usage: --weeks N (integer)")
                return EXIT_GAP
        elif a == "--json":
            as_json = True
        elif a == "--record":
            do_record = True
        elif a == "--note":
            i += 1
            if i >= len(args):
                print("usage: --note TEXT")
                return EXIT_GAP
            note = args[i]
        else:
            print(f"unknown argument: {a}")
            print(__doc__)
            return EXIT_GAP
        i += 1

    rep, gaps = build_report(weeks, now_utc())
    if rep is None:
        for g in gaps:
            print(f"CANNOT JUDGE: {g}")
        return EXIT_GAP
    if as_json:
        print(json.dumps(rep, indent=2))
    else:
        print_report(rep)
    if do_record:
        record_dora(rep, note)
    return EXIT_PASS


if __name__ == "__main__":
    sys.exit(main())
