---
name: verify
description: Final adversarial check before shipping a code change. Runs the repo's gates and a fresh pi session that reviews only the diff and acceptance criteria, prompted to disprove. Honest reporting with a hard iteration cap of 3.
---

# Verify

Two independent checks. Both must be honest.

## 1. Gates

Run the repository's test, lint, and build commands. Show real output.
Red: fix and rerun. Never edit a test to make it pass — report blocking
gates instead.

## 2. Fresh reviewer

Never judge your own work from this session. Spawn a cold reviewer that
sees only the diff and the acceptance criteria — not your reasoning.
Criteria come from the approved plan file
(`~/.pi/agent/plans/<repo>-<slug>.md`) or the user's own message — quoted
verbatim into the reviewer prompt. Never review against your own
paraphrase of what was approved; if the plan file and your paraphrase
disagree, the plan file wins and the disagreement is itself a finding.
If neither source exists, stop and ask the user rather than inventing
criteria.

```bash
git diff <base>...HEAD > /tmp/verify-<task>.diff

pi --print --tools read,grep,find,ls \
  "You are a hostile code reviewer. Read the diff at @/tmp/verify-<task>.diff
   and attack it: real bugs, missing tests, edge cases, security problems,
   and scope violations — anything built that the acceptance criteria below
   did not ask for. Read repository files for context as needed. Report each
   finding citing the diff line. Findings only, no praise. If nothing is
   wrong, list the exact checks you performed and say 'no findings'.
   Acceptance criteria: <quoted verbatim from the approved plan file>"
```

A fresh session can still miss things; the gate run above is the
deterministic backstop.

## Record the phase

When the review is done, record it for the ship gate:
`~/.pi/agent/skills/ship/scripts/factory-gate.py record verify --exit N
--note "findings resolved/unresolved, iterations used"`. Honest notes
only — the record is part of the evidence.

## Loop

Each actionable finding → fix → rerun gates → rerun the reviewer. Hard cap:
**3 iterations**. A fix applied after the final reviewer pass is covered
by gates only — report it as not re-reviewed by a fresh session.

## Report

State the truth: gate results, findings resolved and unresolved,
iterations used. Cap reached with findings open → say so plainly and stop.
Never claim success. Never raise the cap. Fixes applied after the last
reviewer run must be reported as gate-verified only, never as fully
verified.
