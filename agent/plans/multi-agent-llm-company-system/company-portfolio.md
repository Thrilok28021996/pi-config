# Company realism wave 3 — plan + acceptance criteria

Tier: Standard. Branch: agent/company-portfolio.

## Acceptance criteria

1. Portfolio ledger (`orchestrator/portfolio.py`): records every run's
   outcome (delivered/abandoned, cost, metrics) into
   `<data_dir>/results/portfolio.json`; `_persist_result` appends to it
   after history write.
2. Post-delivery signal: `record_signal(data_dir, ref, signal, note)`
   with signal in {ok, reverted, regression}; invalid signal raises
   ValueError, unknown ref raises LookupError; `portfolio_summary`
   reports totals, delivered, abandoned, reverted, revert_rate, cost.
3. Portfolio decision: `rank_candidates(candidates, data_dir)` drops
   candidates whose latest record was abandoned or reverted, prefers
   never-tried, then delivered.
4. Verification budget refinements: extra QA pass only runs when the
   first verdict passed (no cost multiplier on failures); all extra
   passes preserved in `artifacts["qa_validation_extra_passes"]`; owner
   recorded after the problem check in analysis and QA.
5. `_persist_result` history read-modify-write is guarded by FileLock.
6. Tests: new tests/test_company_portfolio.py covers 1-5; suite green.
7. Housekeeping: ~/.pi untracked plans/ledgers committed.
