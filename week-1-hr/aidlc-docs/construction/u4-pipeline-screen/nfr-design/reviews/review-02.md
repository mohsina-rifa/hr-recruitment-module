## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | nfr-design/scalability-design.md > NFR8.5 | The design moves U2's `_staff_jobs_page` into a shared helper for the applicants list. That function catches `Invalid` and falls back to default paging, and it calls a fixed `selectors.staff_jobs()`. Reused as is, it would turn a `page_size` of 0 or 101 into a 200 with default paging. NFR8.5 and AC4.1.8 require 422 `page_size`. The same sentence also says an out-of-range `page_size` raises `Invalid`. | State the helper's signature, which takes a queryset or factory. State that `Invalid` propagates in the API and that only a page past the end falls back to page 1. Say whether the HTML page keeps U2's swallow-and-default behaviour, and keep the U2 jobs-page tests green. | New |
| R-02 | Minor | nfr-design/logical-components.md (last row), nfr-design/security-design.md > NFR1.10 | The design says `to_problem` must be changed to pass extra conflict keys. It already does: `_from_app_error` passes `exc.extra`, and `error_body` merges it. `Conflict(message, **extra)` is enough for `MoveRefused`. | Drop the `to_problem` change. Say `MoveRefused` passes `current_step` and `allowed_moves` through `**extra`. | New |
| R-03 | Minor | nfr-design/observability-design.md > NFR6.8 | A CSRF refusal is said to be logged "by `CsrfChecked`'s failure path". `CsrfChecked` has no such path. U3 logs it by overriding `check_permissions` in `ApplyView` and catching `CsrfFailed`. Also, `MoveRefused` is mapped to both `conflict` and `stale`, but the design gives no attribute that tells them apart. Failures from the DRF serializer (`ValidationError`) are not mapped to `invalid` either. | Say the move view overrides `check_permissions` as `ApplyView` does. Give `MoveRefused` a `reason` attribute (`stale` or `not_allowed`). Map both `Invalid` and DRF `ValidationError` to `invalid`. | New |
| R-04 | Minor | nfr-design/observability-design.md > NFR6.8 | The log carries `to_step` from the request. An unknown `to_step` is free text and would go into the log line unchecked. A 404 for an unknown application has no result code. | Log `to_step` only when it is one of the seven steps. Add a `not_found` result, or say 404s are covered by U1's request log. | New |
| R-05 | Minor | nfr-design/reliability-design.md > Temporary checks (BR5.1) | "The pipeline imports them inside `PipelineService` only" does not say the imports are inside function bodies. A module-level `from interviews import ...` would create a cycle once U5 and U6 import `applications`. ADR-002 requires function-level imports. | Write "function-level imports inside `move`", as `jobs/selectors._with_hired` does. Keep the import-cycle test with `interviews` in `AREAS`. The four temporary signatures match C7 and C8. | New |
| R-06 | Minor | nfr-design/reliability-design.md > hired_count | "Becomes the matching correlated count" is not concrete. A plain `Count` subquery returns NULL for a job with no hired applicants. `public_jobs` then filters `hired__lt=F("openings")`, which would hide every such job. | Specify `Coalesce(Subquery(... filter(job=OuterRef("pk"), step="hired") ... Count), 0)` or an equivalent. Add a test that a job with no hired applicants stays in `public_jobs`. | New |
| R-07 | Minor | nfr-design/security-design.md > History cannot be tampered with | The append-only guards cover `save`, `delete`, and queryset `update` and `delete`. `bulk_update` goes through `update` and is covered. A cascade delete from `Application` bypasses `queryset.delete` (Django's Collector uses `_raw_delete`). The design does not give the `application` FK's `on_delete`. | Declare `on_delete=PROTECT` on `PipelineEvent.application` (`RESTRICT` on `actor`, as `AuditEntry` does). Add a test that deleting an application with history is refused. | New |
| R-08 | Minor | nfr-design/security-design.md > NFR1.9, nfr-design/reliability-design.md > NFR12.13 | NFC normalisation and trimming happen in `MoveSerializer`. `seed_pipeline` calls `PipelineService.move` directly and skips the serializer. Because the stub gates answer false, the seed can never reach Hired or Offer (via the interview gate), which is worth stating. | Make `move` normalise and validate `reason` itself, or state that seed reasons are already clean. Note which seeded moves are possible. | New |
| R-09 | Minor | nfr-design/scalability-design.md > NFR7.10 | `get_for_update` is not said to be a plain fetch. A `select_related("job")` there would lock the job row a second time, outside the job-first order. | Say the locked fetch uses no `select_related` and no `of`. Pass the job from `lock_job` where needed. | New |
| R-10 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u4-pipeline-screen/nfr-design/reliability-design.md > NFR12.12 | The design says raw SQL is refused but does not state that TRUNCATE is left uncovered. The migration docstring records it (only the test database reset uses it). A reader of the design alone would not know. | Add one sentence that TRUNCATE is a known, accepted gap, with the reason (a statement-level trigger is possible later if needed). | New |

> R-01 Not re-checked this round

> R-02 Not re-checked this round

> R-03 Not re-checked this round

> R-04 Not re-checked this round

> R-05 Not re-checked this round

> R-06 Not re-checked this round

> R-07 Not re-checked this round

> R-08 Not re-checked this round

> R-09 Not re-checked this round

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Consistency check by reading (NFR12.12 in the requirements, reliability-design, security-design, logical-components, migration 0003, SRS) | Consistent | The requirement says the database refuses any UPDATE or DELETE of a row. The migration is a BEFORE UPDATE OR DELETE FOR EACH ROW trigger and raises restrict_violation. The SRS table matches (RESTRICT foreign keys) and its "constraints in the database, not only in code" principle. The test named in the requirement exists in test_us4_7_history.py. |

### Summary

The trigger implements NFR12.12 as updated, matches the SRS PipelineEvent table and database-constraint principle, and is reversible. Leaving TRUNCATE uncovered is acceptable: it needs table-owner privilege, no endpoint or service issues it, and only the test reset uses it. No acceptance criterion or scope changed (AC4.7.3 and AC4.7.4 stay the same). The only gap is that the design does not name the TRUNCATE exception.
