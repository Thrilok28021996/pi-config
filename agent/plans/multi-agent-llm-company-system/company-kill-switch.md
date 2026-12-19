# Company realism changes — plan and acceptance criteria

Tier: Standard. Branch: agent/company-kill-switch. Five changes.

## Acceptance criteria (verify against these verbatim)

1. Escalation has a terminal rung: EscalationAction.ABANDON exists;
   EscalationManager(max_rounds=8) returns ABANDON when round exceeds
   the ceiling; it still returns strategies within budget.
2. The workflow abandons instead of "never stop": QA-failure escalation
   branch handles ABANDON; the legacy QA and CEO loops stop with an
   abandonment artifact (reason, rounds, recommendation) and FAILED
   phase at the rework ceiling instead of reworking forever.
3. QA holds a hard gate: a "fail" QA verdict blocks CEO approval before
   the CEO is called (approval_blocked_by=qa); a passing verdict does
   not block.
4. Budget inversion: meetings are off by default (enable_meetings
   default False); design debate is opt-in (enable_debate default off).
5. Outcome metrics recorded in artifacts on every run: approval_rounds,
   rework_rounds, delivered, abandoned, round_cap.
6. Regression tests added (tests/test_company_realism.py); existing
   suite passes; lint ratchet clean.

## Scope fence (files)

orchestrator/escalation.py, orchestrator/workflow.py,
orchestrator/phases/design.py, orchestrator/phases/approval.py,
tests/test_escalation.py (old never-gives-up wrap test updated for the
new cap), tests/test_company_realism.py (new).
