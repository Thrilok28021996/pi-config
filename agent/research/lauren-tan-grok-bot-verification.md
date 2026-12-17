# Lauren Tan (poteto) — AI coding at scale: claims, verification, and workflow

> Research note for the Software Factory workflow. Compiled from live
> sources on 2026-12-14 (Hacker News via Algolia API, GitHub API, YouTube
> page metadata). Every claim below is labeled with its evidence class:
> [VERIFIED], [SELF-REPORTED], [UNVERIFIED], or [DISPUTED].

## Who she is

- Lauren Tan, handle **poteto** (github.com/poteto, x.com/poteto).
- GitHub profile: name "lauren", company **@xai-org**, bio "Software
  Engineer @xai-org & @react compiler core team", ~26.3k followers, 85
  public repos. [VERIFIED via GitHub API]
- Long public history: co-presented the React server-components RFC talk
  with Dan Abramov (2020). [VERIFIED via HN 2020 thread]
- Works on the **Grok Bot** team — the agent product released by the
  org she and HN commenters variously call SpaceXAI / SpaceXSI / xAI
  (the talk lists "SpaceXSI"; her GitHub pins @xai-org; Grok is xAI's
  model family). Treat the org naming as fuzzy. [PARTIALLY VERIFIED]

## The claim, corrected

The claim as it circulated: "SpaceX merges 11,000 PRs/month, only 0.5%
need rework."

What her talk description actually says (AI Engineer conference, talk
"All Code Is Slop (Except Mine)", youtube.com/watch?v=O_zcc6Xl12g,
chapter 13:32):

> "11,000 pull requests in one month, with a **revert rate** around
> 0.5%."

Three corrections that matter:

1. **0.5% is the revert rate, not a rework rate.** Revert = merged then
   rolled back. "Needed fixes/touches" would be a much larger number.
   This is the narrow-definition caveat predicted in my earlier
   analysis: a survivorship metric, not a quality metric.
2. **Scope is the Grok Bot team**, not SpaceX flight software or all of
   SpaceX. The team ships an AI agent product with extreme gate density.
3. **It is a self-reported team metric.** No independent audit of the
   11,000 or the 0.5% exists in the public corpus. [SELF-REPORTED]

## Her workflow — chapter-verified from the talk

The methodology that (she says) produces those numbers:

1. **Trust pyramid** — confidence in agent output starts at cheap
   deterministic checks and only then climbs to expensive judgment.
2. **Enforceable architecture ("Dune")** — architecture rules live in
   tooling that fails builds, not in documents that get ignored.
3. **Replacing comments with lint rules** — she *removes* markdown files
   and code comments because downstream agents over-index on prose and
   get over-constrained by it. Every written intention becomes an
   enforced rule instead.
4. **Runtime verification + feature maps** — behavior checked at
   runtime, mapped to features.
5. **Formal verification: TLA+ and Lean** — specs proven, not tested,
   for critical properties of the agent product.
6. **Spending tokens on verification** — the LLM budget is weighted
   toward proving correctness, not generating code.
7. **Cursor agents driven by pstack** — her orchestration stack, public
   at github.com/cursor/plugins/tree/main/pstack (10 entries,
   inspectable). [VERIFIED to exist]
8. Her stated philosophy (paraphrased by HN reader codedrift_): *"How
   do I turn this PR comment into something I never have to ask about
   again?"* — every human review remark is converted into a permanent
   deterministic check. [SELF-REPORTED, widely quoted]

## Have developers verified the claims?

| Aspect | Status | Evidence |
|---|---|---|
| She exists, role, team | [VERIFIED] | GitHub API, conference page, HN corpus |
| Talk exists with the stat | [VERIFIED] | YouTube description/chapters, ai.engineer listing |
| pstack tooling exists and works | [VERIFIED by third party] | HN user brightball (2026-10-30) ran her "pstack via Dr Eggbot" independently: "completed 5 phases... about 15 PRs. Reviews caught several things and sent them back premerge." |
| 11,000 PRs/month | [SELF-REPORTED] | No independent audit found |
| 0.5% revert rate | [SELF-REPORTED] | No independent audit found |
| The methodology's merit | [DISPUTED but mostly praised] | HN engineers (xnorswap, robertwer, nl) call the talk the best articulation of verification-first AI development: "deterministic verification that allows her to ship hundreds of PRs per week and still trust the result." Skeptics: one commenter called her "a professional larper"; others dismiss Grok Bot as marketing; the Grok Bot launch thread was flag-bombed on HN (Musk association) and moved by mods. |

Note the mismatch: HN readers paraphrase her throughput as "hundreds of
PRs per week" — the 11,000/month figure appears only in her own talk
materials.

## What she does that our factory workflow does not

Mapping to the Software Factory pipeline built in this workspace:

| Her way | Our way | Gap |
|---|---|---|
| Intent → lint rules; prose removed because agents over-index on it | Skills + AGENTS.md are prose-first; one machine gate (factory-gate.py) | She enforces; we instruct |
| Full deterministic ladder: lint → tests → runtime → formal (TLA+, Lean) | pytest + ruff ratchet + one pre-ship script | Missing layers: runtime verification, formal methods |
| Tokens spent mostly on verification | Tokens spent on generation + ceremony | Budget weighting inverted |
| Fleet parallelism: many Cursor agents, many small PRs | One agent, one branch, serial epic-scale tasks | Unit of work is PR vs epic |
| Instrumented: PR counts and revert rates are measured | Metrics only since factory-gate ledger; per-branch, not aggregate | No throughput/rework metrics over time |

The convergence is real: her "turn review comments into checks" is the
machine-gate argument we reached independently in the factory-gate
round; her trust pyramid is our tier system with teeth. The divergence
is enforcement density and prose dependence.

## Sources (fetched 2026-12-14)

- Talk: https://www.youtube.com/watch?v=O_zcc6Xl12g ("All Code Is Slop
  (Except Mine) — Lauren Tan, SpaceXSI", AI Engineer; stat + chapters
  read from the watch-page metadata)
- Talk listing: https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine
- GitHub: https://api.github.com/users/poteto (org @xai-org)
- pstack: https://github.com/cursor/plugins/tree/main/pstack
- HN threads (via hn.algolia.com): story 50529612 "How the Claude Code
  team thinks about verification" (300 pts, 2026-11-17); story 49261532
  / 49261514 "Grok Bot by SpaceXAI" (2026-08-11); comments by
  robertwer, xnorswap, nl, codedrift_, brightball, manmal, solumos,
  Creamsicle47, ftchd
- Historical: React server components RFC talk (2020) co-presented with
  Dan Abramov

## Open questions

1. What exactly counts as a "PR" in the 11,000 — agent-authored only?
   Dependency bumps? Multiplied across how many engineers?
2. Is 0.5% measured at 30 days post-merge or at-the-time-of-talk?
3. "Dune" — which tool exactly (name confirmed only in the chapter
   title); needs the transcript to resolve.
4. Org naming: talk says SpaceXSI, GitHub says @xai-org — one org or a
   joint team? Fetch the full transcript when accessible.

## Verdict

The claim is **real as a statement she made, correctly quoted with two
corrections** (revert, not rework; Grok Bot team, not SpaceX-at-large),
and **unreplicated as a number** — but the *methodology behind it is
public, partially machine-verifiable (pstack), independently exercised
by at least one third party, and treated by working engineers as the
best current articulation of verification-first AI development.
