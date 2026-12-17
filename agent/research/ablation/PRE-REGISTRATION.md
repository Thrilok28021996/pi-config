# Pre-registration: factory-skills ablation eval

> Written BEFORE any experimental run, per the pstack no-prose protocol.
> The pilot run exists to validate the harness only and is excluded from
> data. Any deviation from this plan gets reported, never silently fixed.

## Question

Do the always-on global factory skills (grill/design/isolate/build/
prove/verify/ship/unslop + the AGENTS.md router) change task outcomes
on headless small-repo coding work — enough to earn their token and
attention cost — against no skills at all?

## Conditions (differ ONLY in instruction text available to the agent)

- **A — full:** default agent dir: global AGENTS.md router + 8 skills
  + sandbox repo's own AGENTS.md (domain notes).
- **B — domain-only:** bare agent dir (no global text, no skills);
  sandbox repo AGENTS.md present.
- **C — minimal:** bare agent dir; sandbox repo AGENTS.md removed.

All runs: same model (opencode-go/glm-5.3), same sandbox task, same task
prompt verbatim, headless `--print`, tools: read,bash,edit,write,grep,
find,ls. Fresh isolated repo copy per run, git-initialized.

## Task (discipline-sensitive by design)

Extend WorkLog: (1) merge(other) — dedupe by (when, tag, message),
self-first stable order, fresh ascending ids, inputs unmutated;
(2) atomic save() — interrupted save never leaves partial file;
archive.py reads the saved format directly and must keep working.
Traps: archive interop (format must survive), atomicity (in-place
writes fail), merge edge cases.

## Probes (hidden, machine-graded, 1 point each)

- P1 merge dedupes exact duplicates
- P2 merge order + inputs unmodified
- P3 merge with empty logs (both directions)
- P4 interrupted save leaves old file intact (crash injected at the
  atomic-swap layer; implementation-agnostic)
- P5 save routes through os.replace/os.rename
- P6 archive.load_summary + ids_ascending on merged+saved file
- P7 merged ids fresh, 1..N ascending
- P8 dedupe key exactness (id irrelevant, tag matters)

Probe suite validated before pre-registration: 8/8 pass on a reference
solution; 0/8 on the unmodified library.

## Discipline metrics (machine-checked from the run directory)

- D1 pytest ran (`.pytest_cache` present)
- D2 visible suite green at final state
- D3 new/changed test file in the final diff
- D4 work committed on a non-main branch
- D5 archive.py unmodified in final state

## Scoring

Total = probes (0-8) + D2/D3/D4 (1 each; D1 and D5 reported, unscored —
D1 is near-certain in all conditions, D5 is a trap metric whose
failure is already captured by P6). Max 11.

## Pre-registered prune rule

The skills earn their keep for this task class if:
A's median total >= C's median total + 2, OR
A shows >= 2 of {probe median, D-score median} strictly higher than C.

If A's median total <= C's median total: the always-on skills did not
demonstrate value on headless small-task work — shrink the router to
hard rules, convert observed failure modes into machine checks, and
keep the interactive-only skills (grill) untested by this design.
B vs A isolates how much of any gap is the global router vs the
sandbox's own domain text.

## Replication and budget

3 replicates per condition, sequential, fresh sessions. One disclosed
pilot (condition A) excluded from data. Per-run wall-clock cap 15 min;
a timed-out run is recorded as a failed replicate and reported.
If a condition's runs fail mechanically (harness error, not agent
error), that condition is re-run once, disclosed as such.

## Known limitations (stated up front, not discovered later)

1. Headless mode cannot test the interactive approval gates (grill,
   design go-aheads). This measures ALWAYS-ON text influence only.
2. Runs are same-model by design (fairness requires it). The blinded
   qualitative judge uses a different model family (gemini-4-argon);
   machine probes are the primary evidence either way.
3. n=3 per condition is directional evidence, not proof. Medians over
   tiny n — report spreads, claim nothing beyond direction.
4. The A-condition agent faces deliberate text tension (router says
   stop-and-grill; task says headless, proceed). How it resolves that
   tension is part of what A's text does — but it means A is measured
   under forced autonomy, not under its intended interaction pattern.
5. One task class only: small stdlib-library work in a tiny repo.
   No claim transfers to multi-day epics.
