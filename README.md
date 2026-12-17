# pi-config

The coding-agent factory I run in [pi](https://github.com/earendil-works/pi-coding-agent):
one router, eight skills, and a machine gate that turn a capable but
unreliable model into a pipeline whose promises are checked, not trusted.

Every coding task is classified by risk tier out loud, then routed:
grill → design → isolate → build → prove + verify → ship. One human
approval per plan. Everything after that approval is machine-checked
evidence — tests re-run fresh, lint ratcheted against the baseline,
secrets scanned, phases recorded in a ledger the ship gate refuses to
skip.

The design principle, learned the hard way and confirmed by
[experiment](agent/research/ablation/RESULTS.md): prose instructs,
gates enforce. Anything a script can check, a script checks.

## Layout

```
agent/                  everything pi loads at startup
├── AGENTS.md           the router: risk tiers, phases, hard rules
├── skills/             eight phase skills
│   ├── grill-me/       intent interrogation (user-invoked)
│   ├── design/         scope fence + threat model, once per plan
│   ├── isolate/        branch per task, never main
│   ├── build/          smallest change, existing architecture wins
│   ├── prove/          failure first, gates fresh, regression pinned
│   ├── verify/         fresh hostile session, criteria verbatim from the plan
│   ├── ship/           machine gate + PR, then stop — human merges
│   │   └── scripts/factory-gate.py
│   └── unslop/         strips AI tells from human-readable text
├── plans/              per-repo plans, phase ledgers, the founding document
└── research/           verification notes, field trips, one ablation study
```

## The machine gate

`agent/skills/ship/scripts/factory-gate.py` is the part with teeth:

- `tier` — audits the diff's risk signals against the declared tier
- `record` — commit-bound phase entries in a per-branch ledger
- `ship` — branch, workflow artifacts, secrets, ledger completeness,
  tier consistency, gates re-run fresh, and a lint ratchet that blocks
  only *new* findings vs `origin/main` (inherited debt passes but gets
  surfaced)

It fails closed: anything it cannot judge (no baseline, missing linter,
crashed tool) is exit 2, reported — never a silent pass.

## New machine

```bash
git clone https://github.com/Thrilok28021996/pi-config.git ~/.pi
pi auth login   # credentials are not in this repo
```

`sessions/`, `models-store.json`, and `bin/` regenerate or stay local —
see `.gitignore`.

## Honest status

What an ablation study actually showed (3 conditions × 3 runs, hidden
probe suite, blinded cross-family judge): on small headless tasks, the
always-on prose added no measurable correctness — the model didn't need
it. What it reliably installed: commit discipline. The response was to
shrink the router and move enforcement into the gate.

Untested, and claimed anyway until someone tests it: the interactive
phases — grill, design approval, adversarial review with a human in the
loop. Read [the results](agent/research/ablation/RESULTS.md) before
trusting any of this for your own work.

## Influences

The verification-first architecture follows the public work of Lauren Tan
([poteto](https://github.com/cursor/plugins/tree/main/pstack)'s pstack
and her AI Engineer talk, "All Code Is Slop (Except Mine)") — same trust
pyramid: deterministic checks first, expensive judgment last, and never
hand the human a check a machine could run.
