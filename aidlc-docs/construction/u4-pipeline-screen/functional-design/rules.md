# Business Rules — u4-pipeline-screen

BMAD agent: Architect (Winston)

Sources: `requirements.md` FR4.1–FR4.11, FR7.3, NFR2, NFR5, NFR7, NFR8, NFR11, NFR14; `stories.md` US4.1–US4.9, AC2.4.5, AC3.2.2, AC3.2.3; `contract-summary.md` C1 (error codes, 409 body with `current_step` and `allowed_moves`), C6 (`PipelineService.move`, `allowed_moves`), C7 and C8 (pipeline side effects and gates), C9 (lock order job → application); answers Q1–Q5 (all A).

```yaml
rules:
  - id: BR1.1
    statement: "The allowed moves depend only on the current step and the step a rejection came from."
    category: policy
    applies_to: "allowed_moves(step, rejected_from)"
    trigger: "listing applicants, showing the move dialog, refusing a move, and every move"
    logic: "applied: forward screening, reject, withdraw. screening: forward interview, back applied, reject, withdraw. interview: forward offer, back screening, reject, withdraw. offer: forward hired, back interview, reject, withdraw. rejected: undo_reject to rejected_from only. hired and withdrawn: none"
    violation: "none (pure)"
    source: [FR4.1, FR4.2]
  - id: BR1.2
    statement: "A reason is required to go back, withdraw or undo a rejection; it is optional going forward or rejecting."
    category: validation
    applies_to: "reason"
    trigger: "move"
    logic: "IF the move's kind is back, withdraw or undo_reject AND the NFC-normalised, trimmed reason is empty THEN 422 naming reason; an optional reason given with a forward or reject move is kept"
    violation: "422 validation_error"
    source: [FR4.2, FR4.3]
  - id: BR1.3
    statement: "A reason is at most 500 characters and is kept as typed."
    category: validation
    applies_to: "reason"
    trigger: "move"
    logic: "NFC-normalise and trim; IF longer than 500 Unicode characters THEN 422 naming reason; Bangla and English are kept unchanged"
    violation: "422 validation_error"
    source: [NFR14, FR4.7]
  - id: BR1.4
    statement: "A move that is not allowed is refused and explains what is allowed."
    category: constraint
    applies_to: "move"
    trigger: "move"
    logic: "IF to_step is not one of allowed_moves(step, rejected_from) THEN 409 conflict with current_step and allowed_moves in the body; nothing changes and no history entry is written"
    violation: "409 conflict"
    source: [FR4.3]
  - id: BR1.5
    statement: "An unknown target step is a bad request, not a refused move."
    category: validation
    applies_to: "to_step"
    trigger: "move"
    logic: "IF to_step is missing or not one of the seven steps THEN 422 naming to_step, before any lock is taken"
    violation: "422 validation_error"
    source: [FR4.3]
  - id: BR1.6
    statement: "Rejecting remembers the step, and undoing returns to exactly that step."
    category: calculation
    applies_to: "rejected_from"
    trigger: "move to rejected; undo_reject"
    logic: "IF moved to rejected THEN rejected_from = the step before the move. IF a rejected applicant is moved to rejected_from with a reason THEN step = rejected_from and rejected_from is cleared. Any other target from rejected is refused by BR1.4"
    violation: "409 conflict (by BR1.4)"
    source: [FR4.2]
  - id: BR1.7
    statement: "Hired and Withdrawn are final."
    category: constraint
    applies_to: "move"
    trigger: "move"
    logic: "IF step is hired or withdrawn THEN allowed_moves is empty, so every move answers 409 with an empty allowed_moves list"
    violation: "409 conflict"
    source: [FR4.2]
  - id: BR1.8
    statement: "Interview → Offer needs a completed interview, and Offer → Hired needs an accepted offer."
    category: constraint
    applies_to: "move to offer; move to hired"
    trigger: "move"
    logic: "IF moving interview → offer AND has_completed_interview(application_id) is false THEN 409 conflict saying a completed interview is needed. IF moving offer → hired AND has_accepted_offer(application_id) is false THEN 409 conflict saying an accepted offer is needed. Both bodies also carry current_step and allowed_moves. Until U5 and U6 replace them, both checks are the temporary versions that answer false (BR5.1)"
    violation: "409 conflict"
    source: [FR4.4, FR4.5]
  - id: BR1.9
    statement: "Closing a job never blocks a move."
    category: policy
    applies_to: "move"
    trigger: "move on an application whose job is closed or past its deadline"
    logic: "The job's open state is not checked by a move; only BR1.1 to BR1.8 and BR2.x decide it"
    violation: "none"
    source: [FR1.4]
  - id: BR2.1
    statement: "A move must send the applicant's current version."
    category: constraint
    applies_to: "version"
    trigger: "move"
    logic: "Under the locks, IF version differs from the stored version THEN 409 conflict with current_step and allowed_moves, even if the move itself would be allowed; checked before BR1.4"
    violation: "409 conflict"
    source: [FR4.8, NFR7]
  - id: BR2.2
    statement: "Simultaneous moves on one applicant give one clear result."
    category: constraint
    applies_to: "move"
    trigger: "two moves at the same moment"
    logic: "Each move locks the job row, then the application row (C9 order), then checks BR2.1; the second request sees the new version and answers 409; exactly one PipelineEvent is written"
    violation: "409 conflict"
    source: [FR4.8, NFR7]
  - id: BR2.3
    statement: "A lock that cannot be taken in time changes nothing and asks the recruiter to try again."
    category: policy
    applies_to: "move"
    trigger: "lock timeout (5 s) or deadlock"
    logic: "IF the database reports a lock timeout or deadlock THEN roll back the whole move and answer 409 try_again"
    violation: "409 try_again"
    source: [NFR7]
  - id: BR2.4
    statement: "A successful move changes the step, raises the version by one and records one history entry, all together."
    category: calculation
    applies_to: "move"
    trigger: "move passes every check"
    logic: "In one transaction: set step (and rejected_from by BR1.6), version = version + 1, write one PipelineEvent (actor, from_step, to_step, reason, created_at = now), write the audit entry application.moved with details {step: {from, to}} only, and run the side effects of BR5.2; answer 200 with the updated applicant"
    violation: "none"
    source: [FR4.7, NFR2]
  - id: BR3.1
    statement: "History is read-only and in order."
    category: constraint
    applies_to: "PipelineEvent"
    trigger: "read, update or delete"
    logic: "History is listed oldest first, id as tiebreaker, at most 100 per page (default 20). No endpoint updates or deletes an entry (405 for the wrong method), the model refuses to save an existing entry again or delete one, and a database trigger refuses any row UPDATE or DELETE"
    violation: "405; refused in code; refused by the database"
    source: [FR4.7, NFR8]
  - id: BR3.2
    statement: "Times are stored in UTC and shown in Dhaka time."
    category: policy
    applies_to: "PipelineEvent.created_at; Application.created_at"
    trigger: "storing and showing"
    logic: "Stored as the UTC now passed in; the API returns ISO 8601 UTC; the screen shows Dhaka time (UTC+6)"
    violation: "none"
    source: [NFR2]
  - id: BR4.1
    statement: "Only a signed-in recruiter sees applicants, history and CVs, and moves applicants."
    category: authorization
    applies_to: "/api/v1/applications…, /recruiter/applicants"
    trigger: "every request"
    logic: "IF not signed in THEN 401 (the page redirects to sign-in); IF signed in as an interviewer THEN 403; IF the application does not exist THEN 404; every write also checks CSRF first (403 csrf_failed)"
    violation: "401, 403, 404"
    source: [FR4.2, FR4.9, NFR5]
  - id: BR4.2
    statement: "The CV downloads as an attachment under its original name and is never served publicly."
    category: policy
    applies_to: "GET /api/v1/applications/{id}/cv"
    trigger: "recruiter opens a CV"
    logic: "Stream the stored file with the content type of cv_type, Content-Disposition attachment with cv_original_name (UTF-8 filename* for Bangla names), no caching, no content sniffing; the stored name stays the generated one; a missing file answers 404"
    violation: "401, 403, 404"
    source: [FR4.9, NFR5]
  - id: BR4.3
    statement: "The applicants list is paged, filtered in the link and sorted stably."
    category: validation
    applies_to: "GET /api/v1/applications"
    trigger: "listing"
    logic: "Filters job and step, sort newest (default, Q5 A) or oldest by applied date with id as tiebreaker, page and page_size 1–100 (default 20); IF page_size is outside 1–100, job is not a positive integer, step is unknown or sort is unknown THEN 422 naming that field; a well-formed job id that does not exist gives an empty list; a page past the end falls back to page 1 (as U2)"
    violation: "422 validation_error"
    source: [FR4.9, NFR8]
  - id: BR4.4
    statement: "Step counts follow the job filter only."
    category: calculation
    applies_to: "StepCounts"
    trigger: "listing"
    logic: "Count applicants per step for the chosen job (or all jobs when none is chosen), ignoring the step filter and paging (Q3 A); every one of the seven steps appears, and the counts add up to the total"
    violation: "none"
    source: [FR4.9]
  - id: BR4.5
    statement: "Each listed applicant carries the moves allowed for them."
    category: calculation
    applies_to: "applicant rows"
    trigger: "listing"
    logic: "Each row includes allowed_moves(step, rejected_from) with kind and reason_required, and the current version"
    violation: "none"
    source: [FR4.9]
  - id: BR4.6
    statement: "The applicants panel always says what is happening, and a refused move keeps the dialog open."
    category: policy
    applies_to: "/recruiter/applicants"
    trigger: "loading, empty result, server error, sending a move, refused move"
    logic: "While loading, show a loading message and do not present old rows as current; with no match, show the empty state; on a 500, show a plain error message, never a blank panel; while a move is sending, show a sending state and disable the dialog's buttons; on a 409 or 422, show the message beside the move control and keep the dialog open; on a 500 to a move, show a plain error and leave the row unchanged"
    violation: "none"
    source: [NFR11, FR4.3]
  - id: BR5.1
    statement: "Until U5 and U6 replace them, the interview and offer checks are temporary versions."
    category: policy
    applies_to: "has_completed_interview, has_accepted_offer, cancel_scheduled, withdraw_open_offer"
    trigger: "move"
    logic: "U4 adds them with the contract signatures, as U1 did for the opening counts: interviews.selectors.has_completed_interview(application_id) and offers.selectors.has_accepted_offer(application_id) answer false; interviews.services.cancel_scheduled(application_id, actor, now) answers 0; offers.services.withdraw_open_offer(application_id, actor, now) answers false. U4 creates the Interviews area skeleton (no models yet) and offers/services.py, and adds both to the ADR-002 import-cycle test. Each carries a comment naming the Unit that replaces it; a unit test checks the pipeline calls them"
    violation: "none"
    source: [FR4.4, FR4.5, FR4.6, FR4.10, FR4.11]
  - id: BR5.2
    statement: "Side effects run inside the move's transaction."
    category: policy
    applies_to: "move"
    trigger: "move passes every check"
    logic: "IF leaving interview THEN cancel_scheduled(application_id, actor, now). IF moving to rejected or withdrawn, or offer → interview THEN withdraw_open_offer(application_id, actor, now). Both run before commit, so a failure rolls back the move"
    violation: "the move is rolled back"
    source: [FR4.6, FR4.10, FR4.11]
  - id: BR5.3
    statement: "hired_count counts the Hired applicants of a job."
    category: calculation
    applies_to: "applications.selectors.hired_count(job_id)"
    trigger: "is-open and openings checks"
    logic: "Replace U1's zero version: count applications of the job with step = hired"
    violation: "none"
    source: [FR1.3, FR4.1]
  - id: BR6.1
    statement: "The seed moves some seeded applicants along the pipeline, once."
    category: policy
    applies_to: "seed command"
    trigger: "make seed"
    logic: "IF no PipelineEvent exists THEN move seeded applications through PipelineService as the seeded recruiter to screening, interview, rejected (with a reason) and withdrawn (with a reason); a second run changes nothing"
    violation: "none"
    source: [FR4.1]
```

## Rules summary

| ID | Rule | Violation |
|---|---|---|
| BR1.1 | Allowed moves depend only on step and rejected_from | — |
| BR1.2 | Reason required for back, withdraw, undo | 422 `reason` |
| BR1.3 | Reason ≤ 500 characters, kept as typed | 422 `reason` |
| BR1.4 | Disallowed move explains what is allowed | 409 `conflict` + `current_step`, `allowed_moves` |
| BR1.5 | Unknown target step | 422 `to_step` |
| BR1.6 | Reject remembers, undo returns to that step | 409 |
| BR1.7 | Hired and Withdrawn are final | 409 |
| BR1.8 | Offer needs completed interview; Hired needs accepted offer | 409 |
| BR1.9 | A closed job never blocks a move | — |
| BR2.1 | Stale version refused | 409 `conflict` |
| BR2.2 | Simultaneous moves: one wins | 409 |
| BR2.3 | Lock timeout or deadlock | 409 `try_again` |
| BR2.4 | Move, version, history and audit together | — |
| BR3.1 | History read-only, ordered, paged ≤ 100 | 405 |
| BR3.2 | UTC stored, Dhaka shown | — |
| BR4.1 | Recruiters only | 401, 403, 404 |
| BR4.2 | CV as attachment with original name | 401, 403, 404 |
| BR4.3 | List paged, filtered, stable sort | 422 |
| BR4.4 | Counts follow the job filter only | — |
| BR4.5 | Rows carry their allowed moves | — |
| BR4.6 | Loading, empty, error and sending states; refused move keeps dialog open | — |
| BR5.1 | Temporary interview and offer checks | — |
| BR5.2 | Side effects in the move's transaction | rollback |
| BR5.3 | hired_count counts Hired | — |
| BR6.1 | Seed moves applicants once | — |
