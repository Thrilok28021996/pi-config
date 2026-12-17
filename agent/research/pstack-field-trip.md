# pstack field trip — how poteto's factory actually works

> Companion to `lauren-tan-grok-bot-verification.md`. Sources: live fetches
> of github.com/cursor/plugins/pstack at v0.15.51 (README 293 lines,
> poteto-mode SKILL.md, playbooks autopilot-full + shipping, interrogate,
> no-prose, agents/poteto-agent + comment-sicko, principles). Fetched
> 2026-12-14. Everything below is read from the shipped files, not
> paraphrase.

## What pstack is

A MIT-licensed, versioned (0.15.51) plugin — the actual workflow Lauren
Tan (poteto) uses daily at Cursor/xAI-GrokBot. Installs in Cursor and
Claude Code. Structure: one mode skill (`/poteto-mode`) routing to 22
playbooks + ~30 skills + 24 principles (one rule per skill) + two
subagents + an automation pack. The mode skill is the router; the
playbooks are the process; the principles are the law.

## The 11,000 PRs/month mechanism (autopilot-full, verbatim-dissected)

The playbook that produces the throughput numbers:

1. **One owner-agent per PR, in parallel, never stacked.** Each owner is
   a background agent that builds, opens its PR *early* (CI runs
   alongside the work), babysits it to green, and merges when cleared.
2. **Code-ready has a definition:** after the slop-strip and the
   no-comments pass, rebased onto current trunk, with the repo's checks
   run on the committed head. Verification runs only on finished code.
3. **Swarm verification — the core rule:**
   > "Only a verdict from an agent that did not write the code counts,
   > because an author checks what it meant to build."
   Fresh verifier agents re-run the gates, prove the load-bearing
   behavior *live on the real surface* (control-ui / control-cli drive
   the app like a user), and audit the diff.
4. **Verdicts bind to `git patch-id`, not commits.** A rebase does not
   invalidate verification unless the patch itself changed. CI green
   alone "never authorizes a merge."
5. **Merge only the contiguous verified run, bottom-up.** Stacks land
   lowest-first; the ceiling stops at the first unverified PR.
6. **Gate-loosening needs a countersign** — the playbook states the
   incentive problem out loud: "the owner is the one who wants green,"
   so any budget raise or allowlist entry needs a verifier's proof plus
   a fresh countersign.
7. **Crash-tolerance is assumed:** "Assume the VM dies. Push each
   finished unit before you start the next." Decision trails in a
   store, stuck-after runtimes recorded per agent kind, `--force-with-lease`
   pinned to the SHA you took over.
8. **A /loop 1h audit layer probes every agent "by its side effects,
   because status text and summaries can hide a stuck child."** Drift
   is "a gap in the record, not a stall"; stuck agents are replaced
   without waiting for their stop to land.
9. **Stand down instantly** on the operator's stop — a hold is a
   zero-writes order.

## Convergences with our factory (independent arrival, both validated)

| pstack | Our factory |
|---|---|
| prove-it-works: "verify against the real artifact, not a proxy, self-report, or 'it compiles'" | prove: "never claim green you did not run" |
| encode-lessons-in-structure: rule becomes lint/runtime check/script, not more text | my round-3 critique: "all its teeth are prose" → factory-gate.py |
| interrogate: adversaries break the diff; **only findings proven by a run survive** | verify: hostile fresh reviewer, iteration cap |
| verdicts bind to patch-id | ledger entries bind to commit, ancestor-checked |
| sequence-verifiable-units: units that each end in a check | prove's "pin it" regression tests |
| unslop (same name, same job) | unslop |
| "No is an acceptable answer... candor over sycophancy" | grill's devil's-advocate rule |
| benchmark-checklist before trusting a measured number | explain-the-number principle |

## The three forks where she chose the opposite of us

1. **Autonomy.** `never-block-on-the-human`: "a wrong decision usually
   costs less than blocking... Proceed, then present." Only irreversible
   actions (force-push, data deletion, customer messages) pause. Our
   pipeline stops for approval at every phase; hers stops for nothing
   reversible. Her humans supervise asynchronously via the catch-up
   layer (`/ketchup`), not via approval gates.
2. **Prose.** `no-prose` doesn't just delete instruction text — it
   *proves the deletion correct*: convert enforceable claims to
   types/lints/tests, verify each new check fails on a real violation,
   then run a **blinded ablation eval** (3 conditions × 3 replicates,
   pre-registered prune rule, cross-vendor judge) and delete any doc
   that fails the bar. We just authored 8 prose skills. Her position:
   every instruction file is a hypothesis that must outperform its own
   deletion.
3. **Parallelism as the shape of work.** swarm (N workers across
   slices), arena (N parallel attempts at one thing, keep the best
   parts), autopilot (parallel PRs, one owner each). Our workflow is
   serial: one agent, one branch, one epic.

## Also notables

- **Multi-model by design:** code → one vendor, review panels → three
   different vendors' models. Cross-vendor panels directly attack the
   "same-model reviewer, same blind spots" weakness our verify has.
- **Comment Sicko:** a read-only subagent that strips comments before
   review — comments are treated as claims requiring enforcement or
   deletion. Matches her talk chapter "replacing comments with lint
   rules."
- **No planning phase, by conviction:** "i don't believe in planning.
   the best spec is code." Uncertainty is settled by 2-3 competing
   prototypes (exhaust-the-design-space), not by interrogation.
- The reply-style rule that summarizes the whole philosophy:
   > "Never hand the human a check you could run."

## What to steal, ranked for our factory

1. **Run-proven findings only** (interrogate): our verify reviewer's
   findings should each carry the command that proves them. Kills
   judgment-call noise; keeps the await-precedence-class catches.
2. **Patch-id verdict binding** (shipping): our ledger already binds to
   commits; extend ship to compare patch-ids so rebase/retry rounds
   don't redo full verification for wording-only changes.
3. **Side-effect probing over status reports** (autopilot step 6):
   our maintain step should judge agents by their artifacts, not their
   summaries.
4. **Countersign on gate-loosening** — encode in factory-gate: any
   allowlist/budget change recorded in the ledger needs a second
   signature entry.
5. **The ketchup layer** — asynchronous catch-up summaries replace our
   synchronous approval gates for Standard-tier work (the
   never-block fork, in a dose small enough to keep).
6. **Blinded ablation for skills** (no-prose step 3): run our 8 skills
   against tasks with/without them before trusting any of this prose.
   We have never done this. Neither has almost anyone.

## Honest caveats

- pstack runs on Cursor / Claude Code, not pi — wholesale install is
  not the point; the playbook *content* is plain markdown and portable
  in structure.
- Version 0.15.51 is a moving target; pin before citing specifics.
- The 11k/0.5% numbers remain self-reported; what *is* inspectable is
  the mechanism, and the mechanism is consistent with the numbers.

## Sources (fetched 2026-12-14)

- https://github.com/cursor/plugins/tree/main/pstack (v0.15.51)
- README.md; skills/poteto-mode/SKILL.md; playbooks/autopilot-full.md;
  playbooks/shipping.md; skills/interrogate/SKILL.md;
  skills/no-prose/SKILL.md; agents/poteto-agent.md;
  agents/comment-sicko.md; principle skills (never-block-on-the-human,
  encode-lessons-in-structure); plugin.json
