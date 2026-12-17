---
name: design
description: Produce a bounded design once per approved plan, immediately after /skill:grill-me — touch-point file list, data/API/schema impact, alternatives with trade-offs, risks and rollback, and a test strategy per acceptance criterion. Follow-up work inside an already-approved design does not re-run it; every newly approved plan — including mid-project features and fixes — does. Skip trivial changes (doc-only, renames, comment edits), but say the skip out loud.
---

# Design

The plan says what. Design says where it lands and how it will be proven —
before a single file changes. Skipping this phase is how a "one bug fix"
ends up touching eleven files nobody agreed to.

## Gate: run design or skip it out loud

**One design per approved plan.** It runs immediately after grill-me,
before isolate. Follow-up work inside an already-approved design does not
re-run it — the existing file list still bounds those edits. A newly
approved plan — including a mid-project feature, fix, or refactor — always
gets its own design pass.

Within a plan, skip — and say so ("skipping design — trivial change") —
only when the change is documentation-only, comment-only, a rename/move
with no logic change, or a single-file tweak with no new behavior.

## Steps

1. **Bound the scope in files.** List every file the change will touch,
   including tests. Anything not on the list is out of bounds. If you later
   need a file that is not listed, stop and tell the user — never quietly
   expand the scope.
2. **Map the impact.** For each touched area: callers, data shapes,
   API/schema/migration effects, concurrency or state changes. State
   "none" where none exists — silence is not an answer.
3. **Model the threats.** Name the assets, the trust boundaries, and the
   top risks with their mitigations — the lightweight version: what would
   an attacker reach through this change, and what stops them? For SaaS or
   security-sensitive changes, load `references/saas-security.md` for the
   standards checklist.
4. **Weigh alternatives.** At least one alternative approach, why the
   chosen one wins, and the cost of being wrong. If there is no real
   alternative, say so instead of inventing a strawman.
5. **Name risks and rollback.** What breaks if this goes wrong, how the
   break would be detected, and how it would be undone (revert path,
   migration back-path, feature flag).
6. **Write the test strategy.** Map each acceptance criterion to the gate
   that proves it: existing test, new regression test, command output, or
   screenshot. A criterion with no gate is a question for the user, not a
   hope.
7. **Present the design with the plan, not after it.** The design is part
   of the grill's single approval: plan and design shown together, one
   go-ahead, never a second round-trip. On approval, write both to the
   plan file under `~/.pi/agent/plans/`.

## Hand-off

After the single approval: `/skill:isolate`, then `/skill:build`. The
build treats the design's file list as the edit boundary.
