# Software Factory Workflow

Applies to repository work in any project. Three rules carry the
system: route by risk tier, one approval per plan, machine gates
instead of prose promises.

## Risk tiers — classify out loud first

Say the tier (and why) in your first reply; downgrading a tier to skip
work is a scope violation. When borderline, take the higher tier.

| Tier | Covers | Phases |
|---|---|---|
| Read-only | explain, review, investigate | Answer directly. |
| Trivial | typo, comment, docs, rename, single-file tweak, no new behavior | Go-ahead → isolate → build → gates → done. No grill, no design, no reviewer. |
| Standard | feature/fix/refactor with new behavior | Grill (plan+design, one approval) → isolate → build → prove+verify → ship. |
| High-risk | security, auth, payments, migrations, data handling, public API | Standard, plus design is mandatory, scans required, verify ≥ 2 passes. |

## Phases

1. No plan, no code — `/skill:grill-me`. One approval covers plan AND
   design; save both to `~/.pi/agent/plans/<repo>-<slug>.md` (outside the
   repo). No further approvals; the PR is the review.
2. `/skill:isolate`
3. `/skill:build` — bounded by the design's file list.
4. `/skill:prove`, then `/skill:verify` (criteria verbatim from the plan
   file). Record each phase:
   `~/.pi/agent/skills/ship/scripts/factory-gate.py record <phase> --exit N`
5. `/skill:ship` — machine gate first:
   `~/.pi/agent/skills/ship/scripts/factory-gate.py ship` — branch,
   artifacts, secrets, ledger, tier, fresh gates, lint ratchet. Green
   CI alone never merges anything. Then PR, watch CI, stop.

After merge: run the gates on `main` locally. Red: reproduce first,
bisect, present revert vs fix-forward — the user's call.

## Hard rules

- Never build features the user did not ask for. Ambiguity is a
  question, not code.
- Never commit to or merge `main`.
- Never commit secrets or credentials — no exceptions.
- A red gate is reported, never routed around. Gate findings the change
  did not cause go in the PR body for the human to judge.
- Never claim success the gates do not show.
- The ledger, not your memory, is what ship checks.
