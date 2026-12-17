# Software Factory — Confirmed Plan

## What

A factory in the pi config: one `AGENTS.md` router plus station skills in
`~/.pi/agent/skills/`, taking every coding task through

**grill → isolate → build → prove → verify → ship (PR) → unslop**

## Decisions

- `grill-me` stays manual-only; the agent pauses and requests it whenever a
  coding task arrives without an approved plan.
- PR-style on GitHub (`gh` installed); local-repo fallback = present diff for
  review, still never commit to `main`.
- A separate `plan` station was cut (folded into `grill-me`, which writes
  `PLAN.md` on go-ahead); `ship` folded into the router.
- `verify` runs a **fresh-session reviewer** via `pi --print`, fed only the
  diff and acceptance criteria, prompted to disprove (risk-1 upgrade path,
  in v1).
- Missing gates, tests, or requirements are never filled silently — they are
  raised as grill questions; minimal gates are created only after the user
  approves.
- `unslop` included. Stack-flexible; nothing hard-coded to Python.
- This build's `PLAN.md` lives at `~/.pi/PLAN.md` (working dir is not a repo).

## Artifacts

| # | Path | Purpose |
|---|---|---|
| 1 | `~/.pi/agent/AGENTS.md` | Router: tiers, station order, no-invented-scope, ship rules |
| 2 | `~/.pi/agent/skills/grill-me/SKILL.md` | Entry gate (edited: pipeline handoff, gaps into questions) |
| 3 | `~/.pi/agent/skills/isolate/SKILL.md` | Branch from `origin/main`, never `main` |
| 4 | `~/.pi/agent/skills/build/SKILL.md` | Structure guidance; project conventions win |
| 5 | `~/.pi/agent/skills/prove/SKILL.md` | Failure-before-fix; run/create repo gates with approval |
| 6 | `~/.pi/agent/skills/verify/SKILL.md` | Gates + fresh disprove-reviewer, honest score, cap 3 |
| 7 | `~/.pi/agent/skills/unslop/SKILL.md` | Human voice for commits, PRs, docs |

## Acceptance criteria

- A coding task without an approved plan → the agent pauses and asks for
  `/skill:grill-me`. No invented features; ambiguity becomes a question.
- Every code change: branch from `main` → failure-before-fix evidence → gates
  green (created only after the user approves creating them) → fresh
  reviewer with honest score → PR with unslopped text → agent stops; the
  human merges.

## Out of scope

CI fleets/schedulers, Greptile or paid services, `settings.json` changes,
language hard-coding.
