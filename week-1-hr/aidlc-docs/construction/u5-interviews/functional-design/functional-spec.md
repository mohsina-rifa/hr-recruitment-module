# Functional Specification — u5-interviews

BMAD agent: Architect (Winston)

U5 implements US5.1–US5.6 from `stories.md`. It also completes AC4.3.6, AC4.4.2 and AC4.6.5, carried from U4. The data shape is in `entities.md` and the decision logic in `rules.md`. This file is the source of truth for the workflows and the interview state machine. Dhaka time is UTC+6 with no daylight saving.

## Workflows

### W1. Schedule an interview (US5.1, US5.2, US5.3)

1. On the Applicants page, the recruiter presses **Schedule interview** on an applicant at Interview (BR6.4). A dialog asks for the interviewer (from `GET /users?role=interviewer`, BR1.6), the start and the end. Each time has a date and a time, entered in Dhaka time, so an interview may cross midnight.
2. The dialog sends `POST /interviews` with `application`, `interviewer`, `starts_at` and `ends_at`.
3. The checks run in this order, and the first failure answers:
   1. 401 or 403, including the CSRF check (BR1.1).
   2. 404 for an unknown application.
   3. 422 for a field, in this order: interviewer (BR1.3), end not after start (BR1.4), Friday or Saturday (BR1.5).
   4. Lock the application row, then 409 if it is not at Interview (BR1.2).
   5. Insert the interview with status Scheduled and `applicant_key` copied from the application.
   6. The database checks the clash constraints. A breach answers 409 `interviewer_clash` or `applicant_clash` (BR2.1, BR2.2, BR2.4).
   7. Write the audit entry (BR3.4) and commit.
4. The answer is 201 with the interview, its times in UTC. The screen shows them in Dhaka time, with "(Dhaka time)".
5. On 409 or 422, the dialog stays open, with the message beside the named field or above the form.

### W2. Reschedule an interview (US5.4)

1. On the Interviews page, the recruiter presses **Reschedule** on a Scheduled row. The same dialog opens, filled with the current interviewer and times.
2. It sends `PATCH /interviews/{id}` with the fields that changed: any of `interviewer`, `starts_at` and `ends_at`.
3. Checks:
   1. Auth, as in W1.
   2. 404 for an unknown interview. The interview is read without a lock, only to learn its application.
   3. 422 if the body changes nothing.
   4. Merge the sent fields over the stored ones (BR3.5), then check the merged values: BR1.3, then BR1.4, then BR1.5. BR1.4 runs before BR1.5, because the weekend check needs an end after the start.
   5. Lock the application row, then lock the interview row and read it again. This keeps the contract's lock order (application → interview), the same order the pipeline uses when it cancels interviews, so a reschedule and a move cannot deadlock.
   6. 409 if the interview is no longer Scheduled (BR3.1), or if the application is no longer at Interview (BR1.2).
   7. Update the same row, so its old slot never clashes with itself. A constraint breach answers 409 (BR2.1–BR2.4).
   8. Write the audit entry with the old and new values, then commit.
4. On any failure, the transaction rolls back and the interview keeps its old times and interviewer (BR3.2).

### W3. Cancel an interview (US5.4)

1. On the Interviews page, the recruiter presses **Cancel** on a Scheduled row. A dialog asks for an optional reason.
2. It sends `POST /interviews/{id}/cancel` with an optional `reason`.
3. Checks, in order:
   1. Auth.
   2. 404 for an unknown interview.
   3. 422 if `reason` is over 500 characters.
   4. Lock the application row, then the interview row (the same lock order as W2), then 409 if the interview is not Scheduled (BR3.1).
   5. Set the status to Cancelled and record `cancelled_at` and the reason.
   6. Write the audit entry with the reason, then commit (BR3.3).
4. The slot is free at once (BR2.3).

### W4. Complete an interview (US5.5)

1. The interviewer opens **My interviews** (`/my/interviews`). It lists only their own interviews (BR4.1), Scheduled first (BR6.2).
2. Once its end time has passed, a Scheduled row shows **Complete**. It opens a note field, which is required, up to 1,000 characters.
3. It sends `POST /my/interviews/{id}/complete` with `note`.
4. Checks, in order:
   1. 401 or 403.
   2. 404 if the interview is missing or belongs to another interviewer.
   3. 422 `note` (BR4.3).
   4. Lock the interview row, then 409 if it is not Scheduled, or if now is before `ends_at` (BR4.2).
   5. Set the status to Completed, record `completed_at` and the note, and write the audit entry. Then commit.

### W5. The pipeline uses interview results (US5.6, AC4.3.6, AC4.4.2, AC4.6.5)

U4's `PipelineService.move` already calls the C7 seams. U5 replaces the two stubs with real code. The pipeline itself is unchanged.

- **The Offer gate:** `has_completed_interview(application_id)` is True when any of the application's interviews is Completed. Interview → Offer succeeds then, and otherwise answers 409 (BR5.1).
- **Leaving Interview:** `cancel_scheduled(application_id, actor, now)` runs inside the move's transaction for every move from Interview: to Offer, back to Screening, to Rejected, or to Withdrawn. It cancels each Scheduled interview and audits each one. It returns how many it cancelled. Completed interviews stay Completed (BR5.2).
- **Rejection from Offer:** U4's rule records Offer as the step the applicant came from (BR5.3). The applicant can now reach Offer, so AC4.4.2 is testable.

### W6. List interviews (US5.1, US5.4, US5.5)

- **The recruiter's list:** `GET /interviews?status=&interviewer=&page=&page_size=` follows BR6.1. The Interviews page is server-rendered with its first page, and Alpine fetches the API for filters, paging and actions, as in U2 and U4. The filters are kept in the link.
- **The interviewer's list:** `GET /my/interviews?page=&page_size=` follows BR6.2.
- **Both screens:** they show the loading, empty and error states, work at 360 px wide, and work with the keyboard only (BR6.3).

## Interview state machine

```mermaid
stateDiagram-v2
  [*] --> scheduled: schedule (recruiter)
  scheduled --> scheduled: reschedule (recruiter)
  scheduled --> completed: complete at or after end (its interviewer)
  scheduled --> cancelled: cancel (recruiter) or applicant leaves Interview
  completed --> [*]
  cancelled --> [*]
```

Text fallback:
- Scheduled is the only starting state.
- A recruiter may reschedule a Scheduled interview, and it stays Scheduled.
- Its interviewer completes it at or after its end.
- It is cancelled by a recruiter, or automatically when the applicant leaves the Interview step.
- Completed and Cancelled are final. Any change to them answers 409.

## Entity relationships (derived from `entities.md`)

```mermaid
erDiagram
  APPLICATION ||--o{ INTERVIEW : has
  USER ||--o{ INTERVIEW : "conducts (interviewer)"
  USER ||--o{ INTERVIEW : "schedules (recruiter)"
  INTERVIEW ||--o{ AUDIT_ENTRY : "is audited by"
```

Text fallback: an Application has many Interviews. Each Interview has one interviewer User and was scheduled by one recruiter User. Every change to an Interview writes an AuditEntry.

## Rules summary (derived from `rules.md`)

- **Who:** recruiters schedule, reschedule, cancel and see all interviews (BR1.1). Interviewers see and complete only their own (BR4.1) and make no moves (BR4.4).
- **When:** the applicant must be at Interview (BR1.2). The end comes after the start (BR1.4). No part may fall on a Friday or Saturday in Dhaka (BR1.5).
- **Clashes:** there are no overlaps for an interviewer, or for an applicant across jobs (BR2.1, BR2.2). Back-to-back is allowed, a cancelled interview frees its slot (BR2.3), and in a race exactly one booking wins (BR2.4).
- **Changes:** only Scheduled interviews change (BR3.1). A reschedule repeats every check (BR3.2). A cancellation reason is optional, at most 500 characters (BR3.3). Every change is audited (BR3.4).
- **Completion:** only at or after the end (BR4.2), with a required note of at most 1,000 characters (BR4.3).
- **Pipeline:** Offer needs a Completed interview (BR5.1). Leaving Interview cancels the Scheduled ones (BR5.2). A rejection from Offer remembers Offer (BR5.3).
- **Screens:** list order and paging (BR6.1, BR6.2); screen states, phone and keyboard (BR6.3); where each action lives (BR6.4).

## Seed

U5 adds invented interviews through `InterviewService`. They include a Scheduled one and a Completed one for the seed applicant at Interview, using the two seed interviewers. The seed runs only when no interview exists yet, and it never touches Friday or Saturday.
