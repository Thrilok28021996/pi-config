---
name: build
description: Structure guidance while implementing a feature or refactor from an approved plan. The project's existing architecture wins; defaults apply only when the repo has no convention. Use when writing or restructuring code.
---

# Build

Follow the approved plan's acceptance criteria with the smallest change
that meets them. Anything the plan did not ask for is out of scope — raise
it as a question instead of building it.

## Architecture

The project's existing conventions, file layout, and patterns win. Only
when the repo has no established convention, prefer this default:

```
Orchestration (actions/routes/handlers)     Reusable mechanics (services)
├── business rules                          ├── provider/SDK interactions
├── state transitions                       ├── command execution details
├── auth / ownership checks                 ├── retries / health checks
├── failure classification                  └── structured results
└── calls service functions
```

**Rule of thumb:** "what this flow means" stays in orchestration; "how to
do this operation reliably" moves to a service.

## Boundaries

- Extract only on repeated mechanics or a concrete benefit (testing,
  provider isolation, transaction boundary). Never speculative abstraction.
- One giant "do everything" function is wrong; so is an interface with a
  single trivial caller wrapped "for later."
- A bug fixed in one path but not its duplicate is the signal to extract —
  extract one block, replace one caller, verify, then migrate the rest.

## Naming and style

Match the repo's existing naming; otherwise use plain, intention-revearing
names. Prefer boring, readable code over clever code — the plan said what
the change must do; do exactly that.
