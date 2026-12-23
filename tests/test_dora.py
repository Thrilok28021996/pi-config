"""Hermetic tests for dora.py — tmp git repos, tmp ledger root.

Every fixture repo is built with pinned commit dates so the 14-day
failure window and the report window are deterministic.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "agent" / "skills" / "ship" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import dora  # must follow the sys.path insert above

BASE = datetime(2026, 12, 20, 12, 0, 0)
NOW = BASE + timedelta(days=3)


def gd(days, hours=0):
    """A fixed git date string, BASE + offset, UTC."""
    return (BASE + timedelta(days=days, hours=hours)).strftime(
        "%Y-%m-%dT%H:%M:%S +0000")


def git(repo, *args, env_extra=None):
    env = dict(os.environ)
    env.update(env_extra or {})
    r = subprocess.run(["git", "-C", str(repo), *args], check=False,
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, f"git {args} failed: {r.stderr}"
    return r


def commit(repo, name, msg, when, content=None):
    f = repo / name
    f.write_text(content or f"# {name} ({msg})\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-m", msg, env_extra={
        "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})
    return git(repo, "rev-parse", "HEAD").stdout.strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    r = tmp_path / "proj"
    r.mkdir()
    git(r, "init", "-b", "main")
    git(r, "config", "user.email", "t@example.com")
    git(r, "config", "user.name", "T")
    monkeypatch.chdir(r)
    return r


@pytest.fixture
def ledger_root(tmp_path, monkeypatch):
    root = tmp_path / "ledgers"
    root.mkdir()
    saved = dora.LEDGER_ROOT
    monkeypatch.setenv("FACTORY_LEDGER_ROOT", str(root))
    dora.LEDGER_ROOT = root
    yield root
    dora.LEDGER_ROOT = saved


def test_revert_counts_as_failure(repo, ledger_root):
    a = commit(repo, "f1.py", "feat: one", gd(0))
    commit(repo, "f1.py",
           f'Revert "feat: one"\n\nThis reverts commit {a}', gd(1))
    rep, _gaps = dora.build_report(4, NOW)
    assert rep is not None
    assert rep["trunk_commits"] == 2
    assert rep["reverted"] == 1
    assert rep["failed"] == 1
    assert rep["failure_rate"] == 0.5


def test_fix_counts_only_with_file_overlap(repo, ledger_root):
    commit(repo, "f1.py", "feat: one", gd(0))
    commit(repo, "f2.py", "fix: unrelated file", gd(1))  # touches f2 only
    commit(repo, "f3.py", "feat: three", gd(2))
    commit(repo, "f1.py", "fix: real fix", gd(3))        # touches f1 -> fixes feat:one
    rep, _gaps = dora.build_report(4, NOW)
    assert rep["trunk_commits"] == 4
    assert rep["fixed"] == 1
    assert rep["reverted"] == 0
    assert rep["failed"] == 1
    assert rep["failure_rate"] == 0.25


def test_fix_outside_14_day_window_ignored(repo, ledger_root):
    commit(repo, "f1.py", "feat: one", gd(-13))
    commit(repo, "f1.py", "fix: late fix", gd(3))  # 16 days later
    rep, _gaps = dora.build_report(4, NOW)
    assert rep is not None
    assert rep["trunk_commits"] == 2
    assert rep["failed"] == 0
    assert rep["failure_rate"] == 0.0


def test_ledger_duration_recovery_reliability(repo, ledger_root):
    commit(repo, "f1.py", "feat: base", gd(0))
    d = ledger_root / "proj"
    d.mkdir()
    entries = [
        {"ts": "2026-12-20T10:00:00", "commit": None, "phase": "tier",
         "exit": None, "value": "standard"},
        {"ts": "2026-12-20T11:00:00", "commit": None, "phase": "prove", "exit": 1},
        {"ts": "2026-12-20T12:30:00", "commit": None, "phase": "prove", "exit": 0},
        {"ts": "2026-12-20T13:00:00", "commit": None, "phase": "verify", "exit": 0},
    ]
    (d / "ledger-agent_x-aaaa1111.json").write_text(json.dumps(entries))
    rep, _gaps = dora.build_report(4, NOW)
    assert rep["active_ledgers"] == 1
    assert rep["lead_time_median_s"] == 3 * 3600       # 10:00 -> 13:00
    assert rep["recovery_median_s"] == 1.5 * 3600      # prove fail -> pass
    assert rep["reliability_judged"] == 3              # prove x2, verify
    assert rep["reliability_passed"] == 2
    assert rep["reliability"] == round(2 / 3.0, 3)


def test_git_only_report_when_no_ledgers(repo, ledger_root):
    commit(repo, "f1.py", "feat: one", gd(0))
    rep, _gaps = dora.build_report(4, NOW)
    assert rep is not None
    assert rep["trunk_commits"] == 1
    assert rep["failure_rate"] == 0.0
    assert any("no ledger data" in g for g in rep["gaps"])


def test_cannot_judge_when_no_commits_in_window(repo, ledger_root):
    commit(repo, "f1.py", "feat: old", "2026-01-01T12:00:00 +0000")
    rep, gaps = dora.build_report(4, NOW)
    assert rep is None
    assert gaps and "no commits" in gaps[0]


def test_cli_cannot_judge_outside_repo(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPTS / "dora.py")],
                       check=False, capture_output=True, text=True,
                       cwd=str(tmp_path))
    assert r.returncode == 2
    assert "CANNOT JUDGE" in r.stdout


def test_record_writes_ledger_entry(repo, ledger_root):
    sha = commit(repo, "f1.py", "feat: one", gd(0))
    rc = dora.main(["--record", "--note", "test run"])
    assert rc == 0
    files = list((ledger_root / "proj").glob("ledger-*.json"))
    assert len(files) == 1
    entries = json.loads(files[0].read_text())
    assert entries[-1]["phase"] == "dora"
    assert entries[-1]["exit"] == 0
    assert entries[-1]["commit"] == sha
    assert "test run" in entries[-1]["note"]
