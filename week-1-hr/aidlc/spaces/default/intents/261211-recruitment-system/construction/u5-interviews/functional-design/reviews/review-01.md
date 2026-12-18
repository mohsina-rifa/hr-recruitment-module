## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/functional-design/functional-spec.md > W2 Reschedule an interview, checks 4 and 5 | W2 locks the interview row first and the application row second. The shared lock order is job, then application, then interview (contract-summary C7 `lock_order`; `app/core/locking.py`). U4's `PipelineService.move` takes the application lock and then calls `cancel_scheduled`, which locks the Scheduled interview rows. A reschedule holding the interview and waiting for the application can deadlock with a move holding the application and waiting for the interview. The deadlock would surface as a 409 `try_again` to a recruiter for no business reason. | Reorder W2 and BR3.2. Read the interview's application id without a lock, lock the application first, then lock and re-read the interview, then check it is still Scheduled (BR3.1) and the application is still at Interview (BR1.2). Alternatively, drop the application lock from reschedule and say why that is safe. State in rules.md that every U5 write takes locks in the order application, then interview. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/functional-design/functional-spec.md > W2 check 3, and entities.md > ScheduleRequest | A reschedule may send only some fields. W2 runs the field checks (check 3) before it reads or locks the interview (check 4), yet BR1.4 and BR1.5 need the merged old and new times. `ScheduleRequest` marks `interviewer`, `starts_at` and `ends_at` as `required: true` while its description says a reschedule may omit them. `core.time.touches_weekend` raises `ValueError` when end is not after start, so BR1.4 has to run before BR1.5. | Say how a partial PATCH is merged: read the current values, overlay the sent fields, then run BR1.3 to BR1.5. State that BR1.4 runs before BR1.5, and that a PATCH with no fields is a 422. Make the required flags in `ScheduleRequest` apply to schedule only. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u5-interviews/functional-design/rules.md > BR1.1 and functional-spec.md > W1 step 1 (`GET /users?role=interviewer`) | The contract gives `/users` to U5 (contract-summary line 56), and the code has no such endpoint yet. No rule defines its response fields, its handling of an unknown `role` value, or that it must not expose email, so the dialog's data is unspecified. | Add a short rule or workflow line: recruiter only, accepts `role=interviewer`, returns id and full name only, answers 422 for an unknown role. Add it to the endpoint coverage. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| traceability sensor (as reported by the caller) | PASS | Not re-run. Every AC5.x and the carried AC4.3.6, AC4.4.2 and AC4.6.5 appear in the coverage list. |
| Manual check, weekend rule (BR1.5 against AC5.3.1 to AC5.3.7) | PASS | Start on Friday or Saturday gives `starts_at` (AC5.3.3, AC5.3.5, AC5.3.7). Start on a working day with a range reaching Friday or Saturday gives `ends_at` (AC5.3.1). The half-open end gives acceptance for Thursday 23:00 to Friday 00:00 (AC5.3.6). Sunday and Thursday cases are accepted (AC5.3.2, AC5.3.4). It matches `core/time.py` `touches_weekend`. |
| Manual check, clash rules, check order and upstream seams | PASS with the Major above | BR2.1 to BR2.4 match the named constraints `no_interviewer_clash` and `no_applicant_clash` and AC5.2.1 to AC5.2.6. Schedule locks the application and then inserts, which is consistent. Cancel and complete lock only the interview, so they cannot deadlock with a move. The stubs `has_completed_interview` and `cancel_scheduled` in `app/interviews/` match C7. U4's move already calls `cancel_scheduled` for every move from Interview, including Withdrawn, which covers AC5.6.4 and AC5.6.5. The gate runs before the side effect. `rejected_from` is already set by U4, which covers AC4.4.2. |

### Summary

The design is implementable. Every acceptance criterion maps to a rule, the Friday and Saturday rule matches AC5.3.1 to AC5.3.7 and the shared helper, and the seams with U4 are consistent. The one real defect is the reschedule lock order, which inverts the contract's lock order and can deadlock with a pipeline move. It should be fixed before Code Generation. The two Minor items are spec gaps to close.
