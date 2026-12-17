---
name: prove
description: Capture the failure before fixing it, then prove the change with the repo's own gates (tests, lint, build). Use for every runtime behavior change; never claim green you did not run.
---

# Prove

## 1. Failure first

Before fixing or building anything: reproduce the current behavior and
capture its output. A bug report becomes a failing test or a captured
command output. No failure capture, no fix.

## 2. Detect gates

Find the repo's gates: test command, linter, build. If any are missing, do
not invent or silently create them — raise the gap as a grill question (or
ask now) and create minimal ones only after the user approves:

- No tests → propose a minimal suite for the acceptance criteria, written
  from the plan, not from reading the code you wrote.
- No linter → propose the stack's standard (e.g. ruff for Python, eslint for
  TS/JS) with a minimal config.
- No dependency or secret scanner (pip-audit / npm audit, gitleaks) and the
  change is security-relevant → propose adding one. A missing scanner is a
  gap to raise, never a silent skip.

## 3. Run gates

Run the repo's own commands. Show the real output. Red gates block shipping.

## 4. After

Rerun the same evidence after the change: the failing test now passes, the
captured command output changes from failure to success.

## 5. Pin it

A behavior fix that ships without a regression test is a fix you cannot
prove survived the next change. Every behavior fix in the diff lands with a
test or captured-output assertion tied to its acceptance criterion — in the
same change, not promised for later. When the repo cannot express the test,
say so in the report instead of claiming coverage.

## Evidence proportion

- CLI/API change → before/after output pairs.
- UI change → before/after screenshots, kept local.
- Docs → verify examples are runnable and links resolve.

## Never

- Never claim green you did not run.
- Never edit, weaken, or delete a gate to make it pass. A blocking gate is
  reported, not routed around.

## Record the phase

When the evidence is captured, record it so ship can machine-check it:
`~/.pi/agent/skills/ship/scripts/factory-gate.py record prove --exit N
--note "one line on what was proven"`. Ship blocks without it.
