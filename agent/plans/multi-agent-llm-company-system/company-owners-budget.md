# Company realism wave 2 — plan + acceptance criteria

Tier: Standard. Branch: agent/company-owners-budget.

## Acceptance criteria (verify verbatim)

1. Outcome metrics persist: each entry in `workflow_history.json` carries
   `outcome_metrics` and `cost_summary` from the run's artifacts (cost join).
2. Verification budget: with meetings off (the default), QA gets one extra
   independent verification pass (`verification_budget` = 1); meetings-on
   gets 0. A failing extra pass fails QA. Budget recorded in artifacts.
3. Single-threaded owners: `orchestrator/ownership.py` defines PHASE_OWNERS
   (one owner per phase), `owner_for(phase)` (ValueError on unknown), and
   `record_phase_owner(workflow, phase)` writing `artifacts["phase_owners"]`.
   Every major phase function records its owner (research, analysis, design,
   implementation, qa, security, delivery, retrospective).
4. Tests added; full suite green; lint ratchet clean; hostile review passed.

## Files

orchestrator/workflow.py (_persist_result, __init__ verification_budget),
orchestrator/phases/quality.py (extra pass),
orchestrator/ownership.py (new),
phase files (ownership recording),
tests/test_company_wave2.py (new),
tests/test_workflow_phases.py (stubs if needed).
