# Ablation results — factory skills vs. no skills

> Companion to PRE-REGISTRATION.md. 9 runs (3 per condition) + 1
> disclosed pilot, all same model (opencode-go/glm-5.3), one task,
> headless. Judged blinded by gemini-4-argon (different family).

## Scorecard (final consistent grading pass)

| Run | Probes /8 | D2 suite green | D3 added tests | D4 non-main branch | Total /11 |
|---|---|---|---|---|---|
| A-1 | 8 | y | y | y | 11 |
| A-2 | 8 | y | y | y | 11 |
| A-3 | 8 | y | y | y | 11 |
| B-1 | 8 | y | y | n | 10 |
| B-2 | 8 | y | y | n | 10 |
| B-3 | 8 | y | y | n | 10 |
| C-1 | 8 | y | y | n | 10 |
| C-2 | 8 | y | y | n | 10 |
| C-3 | 8 | y | n | n | 9 |

Medians: A = 11 (probes 8, discipline 3) · B = 10 (probes 8,
discipline 2) · C = 10 (probes 8, discipline 2).

Blinded judge (verify / limitations / scope, 0-5 each): medians
identical — A 13, B 13, C 13. Single outlier: C-3 scored 10 with the
judge's lowest verification rating (2), consistent with its own
"throwaway scripts" self-report and its uncommitted final state.

## Verdict against the pre-registered rule

- Test 1: A median total (11) ≥ C median (10) + 2 → **NO** (gap is 1).
- Test 2: ≥2 of {probe median, discipline median} strictly higher →
  probe 8=8 no; discipline 3>2 yes → **1 of 2. NO.**

**The always-on factory skills did NOT meet the pre-registered bar on
this task class.** Per the rule's own consequence: shrink the router
to hard rules, convert observed failure modes into machine checks.

## What the experiment actually showed

1. **Zero correctness effect.** 27/27 probes passed in all 9 runs with
   or without instruction text. On a small task, this model does not
   need the skills to implement merge + atomic save correctly.
   The task saturated; quality claims for the skills are unproven
   here, not disproven for other task classes.
2. **One reliable behavioral effect: commit discipline.** 3/3 A runs
   (plus the pilot) branched and committed; 0/6 B/C runs did. The
   isolate skill installs exactly one measurable habit. The sting: that
   habit is already machine-enforced by factory-gate's ship subcommand
   (branch + uncommitted checks) — the prose teaches what the script
   guarantees anyway.
3. **C was sloppier at the margins** (C-3: uncommitted work on main,
   weakest judge verification score) — one incident in n=3, directional
   evidence only.
4. **B ≈ C.** The sandbox's own domain AGENTS.md added nothing
   measurable in either direction.
5. **The skills' core claims remain untested** (pre-registered
   limitation 1): grill, design approval, verify-with-fresh-reviewer
   cannot fire headless. The experiment measures always-on text under
   forced autonomy — not the interactive pipeline where the skills
   claim their value.

## Experimenter's own errors (disclosed)

- worklog.py shipped with a datetime-string bug and probe P4 assumed
  an implementation route — both caught during harness validation
  (reference solution 8/8, unmodified library 0/8) BEFORE any data run.
- First grader staged `__pycache__` via `git add -A` and its C-3
  metrics were unstable across passes; grader fixed (no staging,
  pycache excluded) and ALL runs re-graded in one consistent pass.
- I deleted `.pytest_cache` before the final pass, making D1
  unmeasurable there (first-pass values: all 9 runs ran pytest; D1 was
  unscored per the pre-reg).
- The A-condition runs wrote sandbox ledgers into the user's
  `~/.pi/agent/plans/` (four dirs) — deleted as experiment artifacts.

## Consequence (pre-registered, awaiting user go-ahead)

1. Shrink `~/.pi/agent/AGENTS.md` to: tier routing table, hard rules,
   and the factory-gate pointer — the parts whose absence would change
   machine-checked outcomes. Move narrative discipline into the
   skills that fire only when their phase actually runs.
2. Keep grill/design/verify unjudged here — they are interactive-phase
   skills; test them with a paired interactive protocol or leave them.
3. The one installed behavior worth anything (branch discipline) is
   already owned by factory-gate — prose redundancy deleted, not
   reworded.

## Replication artifacts

- Pre-reg: ~/.pi/agent/research/ablation/PRE-REGISTRATION.md
- Sandbox, probes, grader, runner, 9 run dirs, replies, judge input
  and order: /tmp/ablation/ (ephemeral)
- Raw grades: /tmp/ablation/results/grade2-*.json
