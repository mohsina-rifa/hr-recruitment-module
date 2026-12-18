# Contract Summary

BMAD agent: Architect (Winston)

Derived from `unit-of-work.md`, `unit-of-work-dependency.md`, `components.md` and `requirements.md`, and restating the approved SRS v1.1 API Specification, Backend Architecture and Core Workflows. It adds no endpoint, field or rule beyond those documents. Where names differ, the SRS v1.1 wins: function names, error codes and owners below are taken from its Components, Time Handling, Backend Architecture and Error Handling sections. Answers: `contract-design-questions.md`.

There are two kinds of boundary:
- **External:** one REST API, used by the browser pages.
- **Inter-unit:** in-process Python calls inside one Django project and one PostgreSQL database (ADR-002).

## Contracts

| # | Provider Unit | Consumer | Mechanism | Owner |
|---|---|---|---|---|
| C1 | u1 to u6 (each adds its endpoints) | External: public web, recruiter screen, interviewer pages | REST over JSON, `/api/v1/` (OpenAPI) | Area that adds each endpoint; `app/openapi.yaml` generated and checked |
| C2 | u1-foundation (Core) | u2 to u6 | In-process Python: time, errors, paging | Core |
| C3 | u1-foundation (Accounts, Audit) | u2 to u6 | In-process Python: permissions, `AuditService.record`, user foreign key | Accounts, Audit |
| C4 | u1-foundation (Jobs), extended by u2-public-jobs | u3, u4, u6 | In-process Python: `JobService` job row lock, `job_is_open` rule | Jobs |
| C5 | u1-foundation, replaced in u4 and u6 | Jobs (u1, u2), Offers (u6) | In-process Python: `hired_count`, `reserved_count` selectors and the `openings_left` rule | Applications (hired), Offers (reserved, `openings_left`) |
| C6 | u3-apply, extended by u4-pipeline-screen | u5, u6 | In-process Python: application step, pipeline services | Applications |
| C7 | u5-interviews | u4 (pipeline side effects) | In-process Python: cancel scheduled, has completed interview | Interviews |
| C8 | u6-offers | u4 (pipeline side effects and hire) | In-process Python: withdraw open offer, has accepted offer | Offers |
| C9 | every Unit | every Unit | Shared schema: one PostgreSQL database, migrations per area, named constraints | Area that owns each table |

## C1 — Public REST API

The full list is in SRS v1.1 under Endpoints. The excerpt below fixes the shared conventions and names which Unit adds each path. The committed `app/openapi.yaml` is generated from the code, and a test fails if the two differ.

```yaml
openapi: 3.1.0
info: {title: Acme Digital Recruitment API, version: "1"}
servers: [{url: /api/v1}]
components:
  securitySchemes:
    session: {type: apiKey, in: cookie, name: sessionid}
    csrf: {type: apiKey, in: header, name: X-CSRFToken}   # every write, including anonymous login and apply
  schemas:
    Error:
      type: object
      required: [status, code, message]
      properties:
        status: {type: integer}            # 401, 403, 404, 405, 409, 415, 422, 503
        code: {type: string}               # validation_error, conflict, try_again, ...
        message: {type: string}
        fields: {type: object, additionalProperties: {type: array, items: {type: string}}}
        current_step: {type: string}       # 409 on a move
        allowed_moves: {type: array, items: {type: string}}
    Page:
      type: object
      properties: {count: {type: integer}, page: {type: integer}, page_size: {type: integer, maximum: 100}, results: {type: array}}
x-units:
  u1-foundation: [/health, /auth/login, /auth/logout, /auth/me, /jobs, "/jobs/{id}", "/jobs/{id}/publish"]
  u2-public-jobs: [/public/jobs, "/public/jobs/{id}", "/jobs/{id}/close", "/jobs/{id}/reopen"]
  u3-apply: ["/public/jobs/{id}/applications"]
  u4-pipeline-screen: [/applications, "/applications/{id}", "/applications/{id}/cv", "/applications/{id}/moves", "/applications/{id}/history"]
  u5-interviews: [/interviews, "/interviews/{id}", "/interviews/{id}/cancel", /my/interviews, "/my/interviews/{id}", "/my/interviews/{id}/complete", /users]
  u6-offers: ["/applications/{id}/offers", "/offers?job=&status=", "/offers/{id}", "/offers/{id}/send", "/offers/{id}/response", "/offers/{id}/withdraw", "/offers/{id}/letter", /clauses]
x-rules:
  status_codes: "200 read/update, 201 created, 204 sign-out, 401 not signed in, 403 wrong role or missing CSRF, 404 not found or outside scope, 409 conflict, 422 invalid input; never 400, never a stack trace"
  times: "instants ISO 8601 UTC; deadline and expires_on are YYYY-MM-DD Dhaka dates"
  paging: "page, page_size (max 100); invalid values 422"
  stale: "moves send version; a different current version answers 409"
```

## C2 — Core

```yaml
shared-schema: core
functions:
  core.time.now_utc() -> datetime                       # the only place the clock is read; services pass now into rules
  core.time.to_dhaka(instant) -> datetime               # SRS Components, core
  core.time.dhaka_date(instant) -> date                 # SRS Components, core
  core.time.deadline_cutoff_utc(d: date) -> datetime    # 18:00 UTC on d = 00:00 Dhaka on d+1; same function for offer expiry (SRS Time Handling)
  core pagination: page, page_size (max 100) -> Page    # 422 validation_error on invalid values
errors:
  raised_by_services: [Conflict, NotFound, "Invalid(field, msg)"]
  mapping:                                              # SRS v1.1 Error Handling, Mapping table (source of truth)
    - {raised: "DRF ValidationError, Invalid(field, msg)", status: 422, code: validation_error}
    - {raised: NotAuthenticated, status: 401, code: not_authenticated}
    - {raised: "PermissionDenied (wrong role) or failed CSRF check", status: 403, code: "forbidden (csrf_failed for CSRF)"}
    - {raised: "Http404, NotFound, out-of-scope record", status: 404, code: not_found}
    - {raised: "Conflict (state, stale version, disallowed move, closed job, no opening)", status: 409, code: "conflict (+ current_step, allowed_moves for moves)"}
    - {raised: "IntegrityError on a named constraint", status: 409, code: "duplicate_application (one_application_per_person), interviewer_clash (no_interviewer_clash), applicant_clash (no_applicant_clash), open_offer_exists (one_open_offer)"}
    - {raised: "IntegrityError on any other constraint", status: "422 if a CHECK on input, else 500", code: "—"}
    - {raised: "PostgreSQL deadlock (40P01) or lock timeout (55P03)", status: 409, code: try_again}
    - {raised: "Malformed JSON or form body (ParseError)", status: 422, code: "validation_error with fields.non_field_errors"}
    - {raised: MethodNotAllowed, status: 405, code: "method_not_allowed with the Allow header"}
    - {raised: UnsupportedMediaType, status: 415, code: unsupported_media_type}
    - {raised: "Database unreachable (health endpoint)", status: 503, code: unavailable}
    - {raised: "Anything else", status: 500, code: "server_error, generic message, logged with a request id"}
seed: "core management command seed: idempotent; imports each area's seed function inside the command (R-07)"
```

## C3 — Accounts and Audit

```yaml
shared-schema: accounts-audit
accounts:
  model: settings.AUTH_USER_MODEL                       # referenced by string only
  permissions: [core.auth.SessionAuth (401 when not signed in), IsRecruiter, IsInterviewer (403 wrong role)]
  selectors.interviewers() -> QuerySet[User]
audit:
  record(actor, action, target, details) -> None        # SRS Components, audit; stores target as target_type and target_id
  rules: "append only; details hold field changes only, never passwords, tokens, CV contents, names or emails; runs inside the caller's transaction"
```

## C4 — Jobs

```yaml
shared-schema: jobs
service: JobService                                    # create, edit, publish, close, reopen; takes the job row lock (SELECT ... FOR UPDATE), always the first lock (job → application → interview/offer)
rules:
  job_is_open(job, now, hired) -> bool                  # pure; published, now < deadline_cutoff_utc(deadline), hired < openings; caller passes hired_count(job_id)
public: "public list and detail exclude Draft jobs"
failure: "closed job on apply → Conflict, 409 conflict; openings below hired + reserved → Invalid(openings), 422 validation_error naming openings"
```

## C5 — Opening counts

```yaml
shared-schema: opening-counts
applications.selectors.hired_count(job_id) -> int       # u1: returns 0; u4: applications at step hired
offers.selectors.reserved_count(job_id, now) -> int     # u1: returns 0; u6: SRS v1.1 rule below; now is passed in (SRS Time Handling: services pass now)
offers.rules.openings_left(openings, hired, reserved) -> int   # pure; owned by Offers (SRS Components, offers); used by OfferService and JobService
reserved_rule: "Sent offers with now < deadline_cutoff_utc(expires_on) (counted out at the cutoff even before they are marked expired) + Accepted offers whose applicant is not yet Hired; Draft, Declined, Expired and Withdrawn reserve nothing; a Hired applicant is counted once, in hired_count"
caller_rule: "always called after lock_job, inside the same transaction; imported inside the calling function"
tests: "u1: both return 0 and Jobs calls them; u4: integration test of hired_count; u6: US6.6 opening-limit and concurrency tests, unit tests for an offer at its cutoff and a Hired applicant with an Accepted offer; after u6 no zero version remains"
```

## C6 — Applications

```yaml
shared-schema: applications
selectors:
  get_for_update(application_id) -> Application         # second lock, after the job
  step_of(application) -> str
services:
  ApplyService                                          # u3: apply(job_id, full_name, email, cv, now)
  PipelineService.move(application_id, actor, now, to_step, reason, version) -> Application   # u4; SRS Backend Architecture
rules:
  allowed_moves(step, rejected_from) -> set[str]        # pure
  normalise_email(str) -> str                           # pure
  validate_cv(bytes) -> "pdf" | "docx"                  # pure
failure: "duplicate → 409 duplicate_application; closed job, stale version or disallowed move → 409 conflict (moves add current_step and allowed_moves); missing reason → 422 validation_error naming reason"
```

## C7 — Interviews (called by the pipeline)

```yaml
shared-schema: interviews
services:
  cancel_scheduled(application_id, actor, now) -> int   # on leaving Interview; same transaction
selectors:
  has_completed_interview(application_id) -> bool       # gate for Interview → Offer
service: InterviewService                               # schedule, reschedule, cancel, complete
rules: ["touches_weekend(start, end) -> bool (Dhaka time)", "overlaps(a, b) -> bool (half-open)"]
failure: "clash → 409 interviewer_clash or applicant_clash; wrong step or not Scheduled → 409 conflict; weekend or end before start → 422 validation_error"
```

## C8 — Offers (called by the pipeline)

```yaml
shared-schema: offers
services:
  withdraw_open_offer(application_id, actor, now) -> bool   # Rejected, Withdrawn, Offer → Interview; same transaction
selectors:
  has_accepted_offer(application_id) -> bool            # gate for Offer → Hired; the job lock is already held
service: OfferService                                  # create, send, respond, withdraw
rules: ["offer_is_expired(offer, now) -> bool", "clauses_for(employment_type) -> list", "openings_left(openings, hired, reserved) -> int"]
failure: "no opening left or expired offer on accept → 409 conflict; second open offer → 409 open_offer_exists"
```

## C9 — Shared database schema

```yaml
shared-schema: database
database: PostgreSQL 17 with btree_gist
migrations: "each area owns its tables and migrations; foreign keys use lazy strings ('applications.Application', settings.AUTH_USER_MODEL)"
named_constraints: [one_application_per_person, no_interviewer_clash, no_applicant_clash, one_open_offer]
lock_order: "job → application → interview/offer"
```

## Contract Ownership Rules

- **Provider owns the contract.** The area that provides a function, model or endpoint owns its signature and its tests. Callers use only what is listed here.
- **REST API changes.** `/api/v1/` changes are additive only. A breaking change to a field or status code needs an approved SRS change. The OpenAPI test fails on any change that isn't documented.
- **In-process changes.** An in-process contract changes in the same commit as every one of its callers and their tests, so `main` keeps working.
- **Unknown fields.** Consumers ignore fields they don't know, so adding a field is safe.
- **Shared time helpers (approved by the person on 2026-12-15).** `now_utc`, `to_dhaka`, `dhaka_date`, `deadline_cutoff_utc` and `touches_weekend` have exactly one implementation, in `core/time.py`. Jobs, Offers and Interviews import them from there and never copy them. Every time-dependent rule and service takes `now` as an explicit argument, including `ApplyService.apply`, `job_is_open`, `offer_is_expired` and `reserved_count`. Only `now_utc()` reads the clock, so tests fix time without mocking (R-04 and R-05 accepted).
- **Retries.** No automatic retries. A 409 `try_again` tells the person to repeat the action.

## Open Questions

| Contract | Question | Blocks |
|---|---|---|
| — | None. Every contract point is fixed by the approved SRS v1.1 and ADRs. | — |
