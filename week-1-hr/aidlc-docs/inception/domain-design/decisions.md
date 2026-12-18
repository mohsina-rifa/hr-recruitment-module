# Domain Design — Architecture Decision Records

BMAD agent: Architect (Winston)

Each decision below was approved in the SRS v1.1 (Components, Data Models, Core Workflows, Decisions Record); it is restated here in ADR form.

## ADR-001: Components by business area

- **Context** — Eight functional requirement groups (FR1–FR8) with tightly linked rules; one learner must be able to explain every line; tests must sit next to the rules they check.
- **Decision** — One component per business area: Accounts, Jobs, Applications, Interviews, Offers, plus Audit, Core and a presentation-only RecruiterScreen. Each has the same inner layers (views, services, pure rules, models).
- **Consequences** — Each requirement group has one home and its tests beside it; pure rule modules meet the team's "unit tests away from the database" practice. Some areas call each other (ADR-002).
- **Alternatives Rejected** — Split by layer (models, services, views apps): every change would touch every app. One single component: too large to reason about and test.

## ADR-002: Deliberate two-way dependencies between Jobs, Applications, Interviews and Offers

- **Context** — A pipeline move must cancel Scheduled interviews and withdraw the open offer in the same transaction (FR4.6, FR4.10, FR4.11); scheduling and creating offers must check the applicant's step (FR5.1, FR6.2); the opening limit in Jobs must count hired applicants (Applications) and reserved offers (Offers) under the job row lock (FR6.6, ADR-006).
- **Decision** — Keep the two-way dependencies Applications ↔ Interviews, Applications ↔ Offers, Jobs ↔ Applications and Jobs ↔ Offers at the business-area level, with no circular Python import. Each area exposes read-only `selectors` (such as `hired_count(job_id)` and `reserved_count(job_id, now)`) that import only its own models, and `services` for writes; another area imports them inside the calling function, never at module top level; model foreign keys use lazy string references. All calls run inside one database transaction.
- **Consequences** — Moves, their side effects and the opening-limit count commit or fail together; no module imports a module that imports it back. The dependencies are documented here and tested (US5.6, US6.10), and one test imports every area module on its own to catch any import cycle.
- **Alternatives Rejected** — Events or signals after commit: side effects could be lost if a later step fails. Merging the three areas: one oversized component.

## ADR-003: Pipeline history owned by Applications, other actions by Audit

- **Context** — Pipeline history is shown per applicant and queried by step (FR4.7); other auditable actions vary in shape.
- **Decision** — PipelineEvent is a typed entity owned by Applications; AuditEntry in Audit holds all other actions with JSON details.
- **Consequences** — Fast, typed history views; two append-only stores to keep immutable.
- **Alternatives Rejected** — One generic log for everything: history queries by step become JSON searches.

## ADR-004: Clause catalogue owned by Offers, copied into each offer

- **Context** — Letters use common plus type-specific clauses (FR6.1, FR6.2); later catalogue edits must not change sent letters.
- **Decision** — Offers owns Clause and copies each used clause into OfferClause.
- **Consequences** — Letters are stable records; small duplication of clause text by design.
- **Alternatives Rejected** — Referencing live clauses: past letters would change silently. A configurable rule engine: out of scope (Q9).

## ADR-005: Interview clash key is the normalised applicant email

- **Context** — "The same applicant" must never be double-booked, and one person may apply to several jobs (FR5.2; confirmed by the person on 2026-12-11).
- **Decision** — Interviews stores `applicant_key` (the application's normalised email) and the database excludes overlaps per key and per interviewer.
- **Consequences** — Clashes are stopped across jobs, even under simultaneous requests; the key is copied, so it is set once when the interview is created.
- **Alternatives Rejected** — Clash check per application only: the same person could be in two interviews at once.

## ADR-006: Opening limit enforced by Jobs' row lock

- **Context** — Hired plus Sent and Accepted offers must never exceed openings, also under simultaneous sends, hires and openings edits (FR6.6, NFR7).
- **Decision** — Jobs exposes the job row lock; Offers (send, accept), Applications (hire) and Jobs (openings edit) all take it before counting.
- **Consequences** — The count and the change are serialised per job; lock order job → application → interview/offer prevents deadlocks.
- **Alternatives Rejected** — A database constraint across rows: not expressible as a simple constraint. Optimistic retry: more complex to explain and test.
