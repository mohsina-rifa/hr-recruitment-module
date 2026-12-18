# Business Rules — u5-interviews

BMAD agent: Architect (Winston)

Times below are Dhaka time (UTC+6) unless they say UTC. Every interview time range is half-open, `[start, end)`, so its end instant is not part of it.

```yaml
rules:
  - id: BR1.1
    statement: "Only a signed-in recruiter schedules, reschedules, cancels or lists all interviews."
    category: authorization
    applies_to: "/interviews, /interviews/{id}, /interviews/{id}/cancel, /users?role=interviewer, the Interviews page"
    trigger: "any request"
    logic: "IF not signed in THEN 401; IF signed in as an interviewer THEN 403; IF a write has no valid CSRF token THEN 403"
    violation: "401 or 403"
    source: [FR5.4, FR7.3, NFR8]
  - id: BR1.2
    statement: "An interview is scheduled only for an application at step Interview."
    category: constraint
    applies_to: "schedule"
    trigger: "POST /interviews"
    logic: "Lock the application row. IF the application does not exist THEN 404. IF its step is not interview THEN 409 conflict, and nothing is stored"
    violation: "409"
    source: [FR5.1]
  - id: BR1.3
    statement: "The interviewer must be a user with the interviewer role."
    category: validation
    applies_to: "ScheduleRequest.interviewer"
    trigger: "schedule or reschedule"
    logic: "IF the user is missing or is not an interviewer THEN 422 naming interviewer"
    violation: "422 interviewer"
    source: [FR5.1]
  - id: BR1.4
    statement: "The end is after the start, and both are stored in UTC."
    category: validation
    applies_to: "ScheduleRequest.starts_at, ends_at"
    trigger: "schedule or reschedule"
    logic: "Dhaka inputs are converted to UTC (10:00 Dhaka is 04:00 UTC) and shown back in Dhaka time. IF ends_at <= starts_at THEN 422 naming ends_at. There is no other length limit (Q5 A)"
    violation: "422 ends_at"
    source: [FR5.1, NFR2]
  - id: BR1.5
    statement: "No interview touches Friday or Saturday in Dhaka time."
    category: validation
    applies_to: "ScheduleRequest.starts_at, ends_at"
    trigger: "schedule or reschedule"
    logic: "IF starts_at falls on a Friday or Saturday in Dhaka THEN 422 naming starts_at. ELSE IF [starts_at, ends_at) includes any instant of a Friday or Saturday in Dhaka THEN 422 naming ends_at. Thursday 23:00 to Friday 00:00 is allowed, because the end instant is excluded. Uses the shared core.time.touches_weekend"
    violation: "422 starts_at or ends_at"
    source: [FR5.3, NFR3]
  - id: BR1.6
    statement: "A recruiter can list the interviewers to choose from, and the list shows no private details."
    category: authorization
    applies_to: "GET /users?role=interviewer"
    trigger: "opening the Schedule or Reschedule dialog"
    logic: "IF not a recruiter THEN 401 or 403. The answer lists active users with the interviewer role, ordered by name, each with only id and name (no email). IF role is missing or is not interviewer THEN 422 naming role"
    violation: "401, 403 or 422"
    source: [FR5.1, NFR8]
  - id: BR2.1
    statement: "An interviewer is never in two overlapping interviews."
    category: constraint
    applies_to: "Interview (scheduled or completed)"
    trigger: "schedule or reschedule"
    logic: "IF another scheduled or completed interview of the same interviewer overlaps [starts_at, ends_at) THEN 409 interviewer_clash. Back-to-back (one ends 11:00, the next starts 11:00) is allowed"
    violation: "409 interviewer_clash"
    source: [FR5.2, BR9]
  - id: BR2.2
    statement: "An applicant is never in two overlapping interviews, across all jobs."
    category: constraint
    applies_to: "Interview (scheduled or completed)"
    trigger: "schedule or reschedule"
    logic: "IF another scheduled or completed interview with the same applicant_key (trimmed, lower-cased email) overlaps THEN 409 applicant_clash, whichever job or interviewer it is for"
    violation: "409 applicant_clash"
    source: [FR5.2, BR9]
  - id: BR2.3
    statement: "A cancelled interview frees its slot."
    category: policy
    applies_to: "Interview (cancelled)"
    trigger: "clash check"
    logic: "Cancelled interviews are ignored by BR2.1 and BR2.2, and they do not count for the Interview to Offer gate"
    violation: "none"
    source: [FR5.4]
  - id: BR2.4
    statement: "Two clashing bookings at the same moment: exactly one wins."
    category: constraint
    applies_to: "Interview"
    trigger: "simultaneous schedule or reschedule"
    logic: "The database exclusion constraints are the final judge. The losing transaction's constraint error becomes 409 interviewer_clash or applicant_clash, and it stores nothing"
    violation: "409"
    source: [FR5.2, NFR7]
  - id: BR3.1
    statement: "Only a Scheduled interview can be rescheduled or cancelled."
    category: constraint
    applies_to: "reschedule, cancel"
    trigger: "PATCH /interviews/{id}, POST /interviews/{id}/cancel"
    logic: "Lock the interview row. IF it does not exist THEN 404. IF its status is completed or cancelled THEN 409 conflict"
    violation: "409"
    source: [FR5.4, FR5.5]
  - id: BR3.2
    statement: "A reschedule repeats every check and ignores the interview's own old slot; when it fails, nothing changes."
    category: constraint
    applies_to: "reschedule"
    trigger: "PATCH /interviews/{id}"
    logic: "Apply the changed fields (times and/or interviewer), then run BR1.2–BR1.5 and BR2.1–BR2.4 as for a new booking, excluding this interview itself. IF any check fails THEN the interview keeps its old times and interviewer"
    violation: "409 or 422, old values kept"
    source: [FR5.5]
  - id: BR3.5
    statement: "A reschedule sends only what changes, and the checks run on the merged values."
    category: validation
    applies_to: "PATCH /interviews/{id}"
    trigger: "reschedule"
    logic: "IF the body has none of interviewer, starts_at and ends_at THEN 422 naming the body (non_field_errors). ELSE the sent fields replace the stored ones, and BR1.3, BR1.4 and BR1.5 run in that order on the result"
    violation: "422"
    source: [FR5.5]
  - id: BR3.3
    statement: "A cancellation reason is optional, at most 500 characters, and is audited."
    category: validation
    applies_to: "cancel"
    trigger: "POST /interviews/{id}/cancel"
    logic: "IF the reason is over 500 Unicode characters after trimming THEN 422 naming reason. ELSE set status cancelled and cancelled_at, store the reason (empty when none was given), and write an audit entry naming the recruiter and the reason"
    violation: "422 reason"
    source: [FR5.4, NFR14]
  - id: BR3.4
    statement: "Schedule, reschedule, cancel and complete each write an audit entry in the same transaction."
    category: policy
    applies_to: "Interview changes"
    trigger: "every successful change"
    logic: "audit.record(actor, action, interview, details). The details hold the times and the interviewer, or the old and new values, or the reason. They never hold the applicant's email or phone"
    violation: "none: the change and its entry commit together or not at all"
    source: [FR4.7, NFR11]
  - id: BR4.1
    statement: "An interviewer sees and completes only their own interviews."
    category: authorization
    applies_to: "/my/interviews, /my/interviews/{id}, /my/interviews/{id}/complete, the My interviews page"
    trigger: "any request"
    logic: "IF not signed in THEN 401. IF signed in as a recruiter THEN 403. IF the interview is another interviewer's THEN 404, the same as a missing one"
    violation: "401, 403 or 404"
    source: [FR5.6, FR7.3, NFR8]
  - id: BR4.2
    statement: "An interview is completed only at or after its end time."
    category: constraint
    applies_to: "complete"
    trigger: "POST /my/interviews/{id}/complete"
    logic: "IF now < ends_at THEN 409 and it stays Scheduled. IF its status is not scheduled THEN 409"
    violation: "409"
    source: [FR5.6]
  - id: BR4.3
    statement: "Completing needs a note of at most 1,000 characters."
    category: validation
    applies_to: "CompleteRequest.note"
    trigger: "complete"
    logic: "IF the note is empty after trimming THEN 422 naming note (Q4 A). IF it is over 1,000 Unicode characters THEN 422 naming note"
    violation: "422 note"
    source: [FR5.6, NFR14]
  - id: BR4.4
    statement: "An interviewer makes no pipeline moves."
    category: authorization
    applies_to: "POST /applications/{id}/moves"
    trigger: "an interviewer calls it"
    logic: "403, as U4's recruiter-only rule already answers"
    violation: "403"
    source: [FR5.6, FR7.3]
  - id: BR5.1
    statement: "Interview to Offer needs a Completed interview."
    category: constraint
    applies_to: "the pipeline move interview to offer"
    trigger: "POST /applications/{id}/moves"
    logic: "interviews.selectors.has_completed_interview(application_id) answers True when at least one of the application's interviews is completed. IF it is False THEN U4's gate answers 409 explaining that a completed interview is needed. Cancelled interviews do not count"
    violation: "409"
    source: [FR4.4, BR8]
  - id: BR5.2
    statement: "Leaving Interview cancels the Scheduled interviews, and each cancellation is audited."
    category: policy
    applies_to: "every pipeline move from interview (to offer, back to screening, to rejected, to withdrawn)"
    trigger: "inside the move's transaction"
    logic: "interviews.services.cancel_scheduled(application_id, actor, now) sets every scheduled interview of the application to cancelled and writes one audit entry each. Completed interviews stay completed. The move and the cancellations commit together"
    violation: "none: if a cancellation fails, the move fails too"
    source: [FR4.11, FR5.4]
  - id: BR5.3
    statement: "A rejection from Offer remembers Offer."
    category: policy
    applies_to: "the pipeline move offer to rejected"
    trigger: "POST /applications/{id}/moves"
    logic: "Now that an applicant can reach Offer, U4's rule sets rejected_from to offer, so undoing the rejection returns the applicant to Offer"
    violation: "none"
    source: [FR4.2]
  - id: BR6.1
    statement: "The recruiter's Interviews list puts upcoming Scheduled interviews first, and its filters live in the link."
    category: policy
    applies_to: "GET /interviews, the Interviews page"
    trigger: "listing"
    logic: "Order: Scheduled interviews by starts_at, soonest first, then Completed and Cancelled ones by starts_at, newest first, with id as the tiebreaker (Q2 A). Filters: status and interviewer. Paging uses the shared paginator: default 20, at most 100. IF page_size is over 100, OR status is not a known value, OR interviewer is not a number THEN 422 naming that field"
    violation: "422"
    source: [FR5.1]
  - id: BR6.2
    statement: "An interviewer's My interviews puts Scheduled interviews first."
    category: policy
    applies_to: "GET /my/interviews, the My interviews page"
    trigger: "listing"
    logic: "Order: Scheduled by starts_at, soonest first, then Completed and Cancelled by starts_at, newest first (Q3 A). Only the interviewer's own interviews are listed. Same paging as BR6.1, with 422 naming page_size over 100. Times are shown in Dhaka time"
    violation: "422"
    source: [FR5.6, NFR2]
  - id: BR6.3
    statement: "The staff screens show their loading, empty and error states, and work on a phone and with the keyboard."
    category: policy
    applies_to: "the Interviews page, the Schedule dialog, the My interviews page"
    trigger: "loading and showing"
    logic: "While loading: a loading message in the panel. With nothing to show: a no-interviews message. On a 500: a plain error message, never a blank panel. Every row and its actions are readable at 360 px wide and usable with the keyboard only"
    violation: "none"
    source: [NFR5, NFR11]
  - id: BR6.4
    statement: "A recruiter schedules from the Applicants page, and manages interviews on the Interviews page."
    category: policy
    applies_to: "the Applicants page, the Interviews page"
    trigger: "showing a row"
    logic: "An applicant at step Interview shows a Schedule interview button that opens a dialog with interviewer, start and end (Q1 A). The Interviews page lists every interview, with Reschedule and Cancel on each Scheduled row"
    violation: "none"
    source: [FR5.1, FR5.4, FR5.5]
```

## Rules summary

| Rule | In short | Answer when broken |
|---|---|---|
| BR1.1 | Recruiters only for scheduling and the full list | 401 / 403 |
| BR1.2 | Applicant must be at Interview | 409 |
| BR1.3 | Interviewer must have the interviewer role | 422 `interviewer` |
| BR1.4 | End after start; Dhaka in, UTC stored | 422 `ends_at` |
| BR1.5 | No Friday or Saturday (Dhaka) | 422 `starts_at` / `ends_at` |
| BR1.6 | Interviewer list for recruiters, id and name only | 401 / 403 / 422 `role` |
| BR2.1 | No interviewer overlap (half-open) | 409 `interviewer_clash` |
| BR2.2 | No applicant overlap across jobs | 409 `applicant_clash` |
| BR2.3 | Cancelled frees the slot | — |
| BR2.4 | A race: exactly one wins | 409 |
| BR3.1 | Only Scheduled can be rescheduled or cancelled | 409 |
| BR3.2 | Reschedule repeats the checks; failure keeps old values | 409 / 422 |
| BR3.5 | Reschedule merges changed fields, then checks | 422 |
| BR3.3 | Cancel reason optional, ≤ 500, audited | 422 `reason` |
| BR3.4 | Every change is audited in its transaction | — |
| BR4.1 | Interviewer sees only their own | 403 / 404 |
| BR4.2 | Complete only at or after the end | 409 |
| BR4.3 | Note required, ≤ 1,000 | 422 `note` |
| BR4.4 | Interviewer makes no moves | 403 |
| BR5.1 | Interview → Offer needs a Completed interview | 409 |
| BR5.2 | Leaving Interview cancels Scheduled ones, audited | — |
| BR5.3 | Rejected from Offer remembers Offer | — |
| BR6.1 | Recruiter list order, filters, paging | 422 |
| BR6.2 | My interviews order and paging | 422 |
| BR6.3 | Loading, empty, error; phone and keyboard | — |
| BR6.4 | Schedule button on Applicants; manage on Interviews | — |
