---
name: unslop
description: Final pass over human-readable text — commit messages, PR titles and bodies, docs, code comments — before shipping. Removes recognizable AI patterns and adds human voice. Never touches code logic.
---

# Unslop

Before any commit, PR, or published doc: scan the text a human will read
and rewrite it so it reads like a person wrote it. Preserve meaning and
technical accuracy exactly.

## Remove

- Puffery: "testament to", "pivotal", "evolving landscape", "setting the
  stage for", "robust and scalable solution".
- AI vocabulary: additionally, crucial, delve, foster, leverage, pivotal,
  showcase, tapestry, underscore, vibrant.
- Fancy "is": "serves as", "stands as", "boasts", "features".
- "Not just X, but Y." — state the point directly.
- Forced rule-of-three; use the natural number.
- Hollow tails: "This ensures maintainability moving forward." Delete.
- Vague attribution: "experts believe", "industry reports suggest". Name
  the source or drop the claim.

## Add

- Opinions — react to facts instead of listing neutral pros and cons.
- Varied rhythm — short sentences. Then a longer one that takes its time.
- Specifics — not "there's a risk here" but "this throws if the config file
  is missing and the app boots anyway".
- "I" where it fits. Some mess is fine; perfect structure looks machine-made.

## Self-audit

Ask: "what makes this obviously AI-generated?" Fix the remaining tells,
then ship the text.

Never modify code, only the prose humans read.
