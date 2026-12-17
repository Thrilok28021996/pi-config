---
name: ship
description: Turn a verified change into a reviewable pull request and stop. Use after /skill:verify passes — bundle evidence (before/after gate output, CLI pairs, screenshots), clean the PR text with /skill:unslop, open the PR with gh or present the diff, watch CI, then stop. Never merge; the human merges.
---

# Ship

Shipping is packaging the evidence, not declaring victory. The change is
done only when a human can review it without trusting you.

## Steps

0. **Run the machine gate first**, before anything else:
   `~/.pi/agent/skills/ship/scripts/factory-gate.py ship` (repo's Python,
   repo root). It re-checks the branch, workflow artifacts, secrets, the
   phase ledger, tier consistency, and re-runs the gates fresh with a lint
   ratchet — only *new* findings block; inherited debt passes but must be
   surfaced. The ledger must already hold `tier`, `prove` (exit 0), and
   `verify` (exit 0) for this branch — record phases as you complete them,
   not at the end. A red gate blocks: fix forward, or surface the exact
   findings in the PR body and let the human decide. Exit 2 (cannot judge)
   is a gap to report, not a pass.
1. **Collect the evidence.**
   - Gate output before and after the change (tests, lint, build).
   - CLI/API changes: before/after output pairs captured in the session.
   - UI changes: before/after screenshots committed under `docs/evidence/`
     and embedded in the PR body via raw URLs.
   - The verify report: findings resolved, findings still open, reviewer
     iterations used — honestly, including anything fixed after the final
     reviewer pass.
2. **Clean the human-readable text.** Run `/skill:unslop` over the commit
   message, PR title, and PR body.
3. **Structure the PR body.**
   - What changes and why, from the approved plan.
   - Acceptance criteria quoted verbatim from the approved plan file —
     never paraphrased.   - Acceptance criteria, each mapped to the evidence that proves it.
   - Security-relevant surface, if any: new endpoints, auth/session
     changes, dependency bumps — named so a reviewer knows where to look.
   - Known gaps and deliberately-untouched areas.
4. **Open the PR** with `gh`. Not a GitHub repo or no `gh`: present the
   full diff in chat for review instead. Either way, **stop** — never
   merge, never push to `main`.
5. **Watch CI** on the PR. Red CI blocks shipping: report it, fix forward
   through `/skill:prove` and `/skill:verify`. Never claim green you did
   not see.

## After merge

Merging is the human's act. Once merged: pull, run the gates on `main`
locally. Red: reproduce the failure before touching anything, bisect to
the cause, and present revert vs fix-forward with their costs — the
user's call. A fix routes through the pipeline again from the top.
