## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/nfr-design/security-design.md > NFR5.24, NFR5.25, NFR5.26 | The design writes `permission_classes = [RoleBeforeCsrf(IsRecruiter)]`. In `app/core/auth.py`, `RoleBeforeCsrf` is a mixin class with `csrf_after_role = True` and `permission_classes = [IsRecruiter, CsrfChecked]`. It is not a callable and takes no role argument, so this line cannot be written as given. It is also recruiter-only. The interviewer write (`MyInterviewCompleteView`) is listed as plain `IsInterviewer`. With `SessionAuth`, CSRF is then checked at sign-in, so a recruiter posting to `/my/interviews/{id}/complete` without a token gets 403 `csrf_failed` where the role rule wants a plain 403. The design never says how the interviewer write gets its CSRF check after the role check. | Name the real mechanism. Recruiter views inherit the `RoleBeforeCsrf` mixin. `MyInterviewCompleteView` sets `csrf_after_role = True` and `permission_classes = [IsInterviewer, CsrfChecked]` itself. Add the test order 401, 403 role, 403 `csrf_failed` for both roles. | New |
| R-02 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/nfr-design/performance-design.md > NFR9.7 | The constraint expression is `TsTzRange("starts_at", "ends_at", "[)")`. No `TsTzRange` exists in the codebase; Django only provides `RangeBoundary`, and the docs define `TsTzRange` as a user `Func`. In a `Func`, a bare string argument is resolved as a field reference, so `"[)"` becomes `F("[)")` and the migration fails with a FieldError. The design does not say where the helper is defined or that migration 0001 must import it. | State that `interviews/models.py` or a small module defines `class TsTzRange(Func)` with `function="TSTZRANGE"` and `output_field=DateTimeRangeField()`. Pass `RangeBoundary()` (which is `[)`) or `Value("[)")` as the third argument. Say that migration 0001 serializes it by import path. Use `RangeOperators.OVERLAPS` for `&&` and `RangeOperators.EQUAL` for `=`. Check that `btree_gist` from `core` migration 0001 is a dependency of the interviews migration. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/nfr-design/performance-design.md > NFR9.6 | The list order says "a `Case` expression that negates the epoch" and "three keys", but four sort keys follow. The first is scheduled-first, then the signed time, then `id`. It is not stated which direction `id` takes or whether the first key is its own `Case`. | Write the `order_by` explicitly: `Case(When(status="scheduled", then=0), default=1)`, then `Case(When(status="scheduled", then=Extract("starts_at","epoch")), default=-Extract("starts_at","epoch"))`, then the `id` direction. Put it in `rules.py` and unit-test it. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/nfr-design/scalability-design.md > NFR7.14 | `complete` locks only the interview row, while `PipelineService.move` and `cancel_scheduled` take the application lock first. There is no deadlock, because `complete` takes a single lock. But a Complete can commit after a move has left Interview. The design does not say what the `has_completed_interview` gate then sees. | Add one sentence saying this race is accepted (a Complete that wins just before the move counts for the gate) or that `complete` re-reads the application step. Add a test for whichever is chosen. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/nfr-design/observability-design.md > NFR6.12 | `audit.services.record` removes only the keys in `PERSONAL_KEYS` (email, full_name, name, password, token, cv), and only at the top level. The `{before, after}` details of a reschedule are nested, and `reason` is free text. The "no personal data" claim therefore rests on the callers sending only ids and times. | State that `before` and `after` hold only `starts_at`, `ends_at` and `interviewer_id`. Add an audit test that checks the exact detail keys. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| traceability sensor (given) | PASS per brief | All 18 NFR IDs are covered. |
| Code cross-check | `locked()`, `get_for_update`, `paginate_or_first`, `touches_weekend`, `record` and the `CONSTRAINT_CONFLICTS` names `no_interviewer_clash` and `no_applicant_clash` all exist with the signatures the design uses. | Reuse is correct, except the `RoleBeforeCsrf` and `TsTzRange` usages above. |

### Summary

The lock order (application, then interview) matches `PipelineService.move` and `cancel_scheduled`, and no deadlock appears. The clash decision is correctly left to the database, and the mapping to 409 already exists. Two Major gaps (the `RoleBeforeCsrf` usage and the `TsTzRange` expression) must be fixed in the written design or at Code Generation. They are within the two-Major allowance, so the verdict is READY.
