# SaaS security and standards reference

Loaded by the design skill when a change touches a SaaS or
security-sensitive surface. Use it to shape the threat model and to name
the standards a reviewer will expect. It maps the landscape — it is not
a certification, and completing it does not make anything "compliant."

## Tier 1 — compliance standards (organizational, not codeable)

Auditors certify the organization, not the repo. Code changes only feed
their evidence pools — controls, logs, and review trails.

| Standard | When it applies |
|---|---|
| GDPR / CCPA | Any personal data of EU/California users: data subject rights, DPAs, 72-hour breach notification |
| SOC 2 Type II | Enterprise B2B buyers refuse to sign without it — auditor-led; Trust Services Criteria: Security, Availability, Confidentiality, Processing Integrity, Privacy |
| ISO/IEC 27001 | The EU/enterprise alternative to SOC 2 |
| PCI-DSS | Storing or processing cardholder data — or scope it away with Stripe/Braintree Checkout |
| HIPAA / FedRAMP | US health data / US government sales |

## Tier 2 — technical standards to engineer against

- **OWASP ASVS** — the concrete verification checklist. Level 1 floor
  for anything public, Level 2 for anything with user accounts, Level 3
  for high-value targets.
- **OWASP Top 10** — the awareness floor: injection, broken auth,
  sensitive-data exposure, broken access control, misconfiguration, XSS,
  insecure deserialization, vulnerable components, logging failures.
- **12-Factor App** — the SaaS architecture baseline: config in env,
  backing services as attached resources, logs as streams, disposable
  processes, dev/prod parity.
- **SLSA** — supply-chain integrity: pinned dependencies, hermetic
  builds, provenance attestation.
- **WCAG 2.1 AA** — accessibility; legally enforced in the EU since
  April 2025 (European Accessibility Act), increasingly litigated in the
  US under the ADA.

## Tier 3 — operational standards

- SLI/SLO discipline with error budgets; publish the uptime tier you
  can actually hold, not the one marketing wants.
- Tenant isolation is a design-time decision: row-level security vs
  schema-per-tenant vs database-per-tenant. Reversing it later is a
  migration; choose deliberately.
- Idempotency for payments and webhooks.
- Zero-downtime deploys (blue-green or canary), with a rehearsed
  rollback.
- Observability: OpenTelemetry traces, structured logs, alerting on
  symptoms users feel.
- RTO/RPO targets with a disaster-recovery plan that has actually been
  run, not just written.

## Design-time threat checklist

Each change type below must have its question answered in the design's
threat model before build:

| Change type | The question |
|---|---|
| New endpoint | Authn: who? Authz: what level? Input validated where? Rate limited? |
| Auth/session change | Token lifetime and rotation, storage location, revocation path? |
| Dependency bump | CVE history of the new version, pinned version, license compatible? |
| New data field | Personal data? Retention period? Tenant boundary respected? |
| New tooling or CI step | Does it receive secrets? Where do they live, who can read them? |
| Executing commands built from model output | Allowlist, quoting, timeout, sandbox — which one is missing? |
| File upload or user-supplied content | Size caps, type validation, storage isolation, malware scan? |
