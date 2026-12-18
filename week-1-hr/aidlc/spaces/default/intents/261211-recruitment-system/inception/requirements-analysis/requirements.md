# Requirements: Acme Digital Recruitment System (project-2)

BMAD agent: Analyst (Mary)

Depth: Standard. Project type: greenfield. Request type: new system, multi-component (REST API with database, public job pages, one recruiter screen).

## Intent Analysis

Acme Digital lost control of a backend engineer hiring round: the post never closed at its deadline, broken and duplicate CVs piled up, a candidate skipped every interview, an interviewer was double-booked, and four offers went out for two openings — one with the wrong employment terms. The CTO wants a recruitment system that **keeps every step in order** so these failures cannot happen again:

- Public job pages that look after themselves (close on time or when full).
- One screen where the recruiter sees every applicant and only allowed moves.
- Interviews that never clash.
- Offer letters that pick the right terms.

Success means each failure in the brief is impossible by construction, and each is proved by a named test.

## Stakeholders and Roles

| Role | Signs in | What they do |
|---|---|---|
| Job seeker | No (public) | Browses and searches published jobs; applies once per job with a CV |
| Recruiter | Yes | Manages jobs, sees every applicant, moves applicants through the pipeline, schedules interviews, builds and tracks offers |
| Interviewer | Yes | Sees only their own interviews; marks them completed with a short note |
| CTO | No (sponsor) | Wants traceable, ordered hiring; no system role |

Sources: brief "For: Recruiters, interviewers and job seekers"; decision [Q1].

## Functional Requirements

### FR1 — Job posts and automatic closing (brief 01)

- **FR1.1** A recruiter creates, edits and publishes a job with: title, description, department, location, employment type, salary range, number of openings (≥ 1) and application deadline (a date). A job moves Draft → Published → Closed. [Q18]
  - Publishing a job, or changing a job's deadline, requires a deadline of today or later in Dhaka time; a past deadline is refused with 422 naming `deadline`. [Q23]
  - AC: Given today is 10 June in Dhaka, When the recruiter publishes a job with deadline 9 June, Then 422 naming `deadline`; with deadline 10 June, Then it is published.
- **FR1.2** A published job stops accepting applications at the end of its deadline date in Dhaka time (UTC+6). For deadline date D, applications are accepted up to and including 23:59:59 Dhaka time on D (17:59:59 UTC on D) and refused from 00:00:00 Dhaka time on D+1 (18:00:00 UTC on D). Applications are never refused before that instant.
  - AC: Given a job whose deadline is today, When a job seeker applies at 23:59 Dhaka time, Then the application is accepted.
  - AC: Given the same job, When a job seeker applies at 00:00 Dhaka time the next day, Then the application is refused with 409 and the job shows as closed.
  - AC: Given the same job, When a job seeker applies at 17:59 UTC on D, Then it is accepted (no premature close).
- **FR1.3** A published job closes as soon as hired applicants equal its openings. [Q2]
  - AC: Given a job with 2 openings and 1 hired, When a second applicant reaches Hired, Then the job is Closed and further applications are refused with 409.
- **FR1.4** Closing is evaluated on every read and every apply request against the server clock, so a job is closed at its deadline even if no background job has run.
- **FR1.5** A recruiter may reopen a closed job only when openings remain (hired < openings) and a new deadline in the future (Dhaka date ≥ today) is given; otherwise 422 naming the field. [Q18]
- **FR1.6** Changing a published job's salary range or employment type does not change existing applications: each application keeps the snapshot taken when it was made (see FR3.6). [Q5]
- **FR1.7** Closing a job (by deadline or by filled openings) stops new applications only. Existing applicants continue through the pipeline, interviews and offers, subject to the opening limit (FR6.6). [Q23]
  - AC: Given a job closed at its deadline with 2 openings and 0 hired, When the recruiter moves an applicant from Screening to Interview, Then the move succeeds.

### FR2 — Public job search and filter (brief 02)

- **FR2.1** The public job list shows published, open jobs, paged (page, page size with a stated maximum) and sorted by a defined order with a stable tiebreaker (default: newest published first, then id).
- **FR2.2** Job seekers filter by keyword (title and description), department, location, employment type and salary; filters combine with AND. The salary filter matches jobs whose range overlaps the searched range. [Q19]
- **FR2.3** Keyword search treats input as plain text, never as query syntax.
  - AC: Given published jobs, When the keyword is `' OR 1=1 --`, Then only jobs containing that literal text are returned (normally none) and no error occurs.
- **FR2.4** Search works in Bangla and English; matching is case-insensitive and Unicode-normalised.
  - AC: Given a job titled in Bangla, When a job seeker searches a Bangla word from the title, Then that job is returned.
- **FR2.5** Invalid filters answer 422 naming the field (for example a minimum salary above the maximum, an unknown employment type, page < 1).
- **FR2.6** Filters, sort and page live in the URL, so a search can be shared, bookmarked and reloaded with the same results.
- **FR2.7** A job's public page shows its details. A closed or full job says so at the top and shows no apply button.

### FR3 — Applying once with a real CV (brief 03)

- **FR3.1** A job seeker applies to an open job with full name, email and a CV file; names accept Bangla and English. No phone field (the brief does not ask for one). [Q25]
- **FR3.2** One application per person per job. Emails are compared case-insensitively after trimming; `A@example.com` and `a@example.com` are the same person. A second application answers 409. This holds after Rejected or Withdrawn too. [Q17]
  - AC: Given an application from `a@example.com`, When `A@example.com` applies to the same job, Then 409 and no second application exists.
  - AC: Given two identical apply requests arriving at once, When both are processed, Then exactly one application exists.
- **FR3.3** The CV must be a real PDF or DOCX, judged by the file's content (signature), not its name or declared type. An image renamed to `.pdf` is refused with 422 naming `cv`.
- **FR3.4** The CV must be between 1 byte and 5 MB (5 × 1024 × 1024 bytes) inclusive; an empty file or a larger file is refused with 422 naming `cv`.
  - AC: exactly 5 MB accepted; 5 MB + 1 byte refused; 0 bytes refused.
- **FR3.5** The apply form checks the CV's type and size in the browser before upload, and keeps every answer when anything fails; the server repeats every check.
- **FR3.6** On creation the application stores a snapshot of the job's salary range and employment type. [Q5]
- **FR3.7** A new application starts at step Applied.

### FR4 — Applicant pipeline (brief 04; "You decide" item 1)

- **FR4.1** Steps: Applied → Screening → Interview → Offer → Hired, with exits Rejected and Withdrawn. [Q3]
- **FR4.2** Allowed moves (recruiter only) [Q4]:
  - Forward exactly one step along the main path.
  - Back exactly one step along the main path, with a mandatory reason.
  - Any active step (Applied, Screening, Interview, Offer) → Rejected.
  - Any active step → Withdrawn, recorded by the recruiter with a mandatory reason; Withdrawn is final. [Q16]
  - Rejected → the step it was rejected from ("undo rejection"), with a mandatory reason.
  - Hired is final; no move out of Hired.
- **FR4.3** Every other move is refused with 409 naming the current step and the allowed moves.
  - AC: Given an applicant at Applied, When the recruiter moves them to Hired, Then 409 and the step stays Applied.
  - AC: Given an applicant at Screening, When the recruiter moves them back to Applied without a reason, Then 422 naming `reason`.
- **FR4.4** Interview → Offer is allowed only when the applicant has at least one completed interview for this application. [Q13]
- **FR4.5** Offer → Hired is allowed only when the applicant's offer is Accepted (see FR6.5).
- **FR4.6** Moving Offer → Interview withdraws the application's open offer automatically: a Sent or Accepted offer becomes Withdrawn and releases its opening; a Draft offer becomes Withdrawn too. The withdrawal and the move are both recorded in the audit trail. [Q14, Q21]
  - AC: Given an applicant at Offer with a Draft offer, When the recruiter moves them back to Interview with a reason, Then the offer is Withdrawn and both events are in the audit trail.
- **FR4.7** Every move records who made it, when (UTC), from step, to step and the reason (if any). The record can be read but never edited or deleted.
- **FR4.8** Two recruiters moving the same applicant at the same time give the same result as one after the other; the stale request answers 409.
- **FR4.10** Moving an applicant to Rejected or Withdrawn withdraws their open offer (Draft, Sent or Accepted becomes Withdrawn) and releases any reserved opening, in the same transaction as the move; both events are audited, and the opening is counted exactly once. Undoing a rejection does not restore the withdrawn offer. [Q21]
  - AC: Given a job with 1 opening and an applicant at Offer with a Sent offer, When the recruiter rejects the applicant, Then the offer is Withdrawn, the opening is free, and a new offer for another applicant can be sent.
  - AC: Given the same rejection, When the reserved-opening count is read, Then it is 0 (not −1 or 1).
- **FR4.11** Moving an applicant out of step Interview (forward to Offer, back to Screening, or to Rejected or Withdrawn) cancels their outstanding Scheduled interviews, recording each cancellation in the audit trail. [Q22]
- **FR4.9** The recruiter screen lists every applicant across jobs (paged, filterable by job and step, sortable), shows how many applicants each step holds, and offers only the moves that are allowed for each applicant.

### FR5 — Interviews never clash (brief 05)

- **FR5.1** A recruiter schedules an interview for an application at step Interview, with one interviewer, a start and an end time entered in Dhaka time, stored in UTC; end must be after start. [Q20]
- **FR5.2** Interviews for the same interviewer, or for the same applicant, never overlap. Times are half-open intervals [start, end): back-to-back is allowed.
  - AC: Given an interviewer booked 10:00–11:00, When another interview is booked 11:00–12:00 for them, Then it is accepted.
  - AC: Given an interviewer booked 10:00–11:00, When another is booked 10:30–11:30 for them, Then 409.
  - AC: Given an applicant booked 10:00–11:00, When another interview for that applicant is booked 10:30–11:00 with a different interviewer, Then 409.
  - AC: Given two clashing bookings submitted at the same moment, Then exactly one succeeds.
- **FR5.3** An interview that overlaps any part of Friday or Saturday in Dhaka time is refused with 422 naming the time field. This is the working-day rule NFR3 applied to interviews. [Q6]
  - AC: Given a booking Thursday 23:30 to Friday 00:30 Dhaka time, Then 422 naming `ends_at`.
  - AC: Given a booking Sunday 10:00–11:00 Dhaka time, Then it is accepted.
  - AC: Given a booking Saturday 23:00–23:59 Dhaka time (Saturday 17:00 UTC), Then 422 naming `starts_at`.
- **FR5.4** Interview states: Scheduled → Completed or Cancelled. A cancelled interview frees its slot; cancelled interviews do not count for clashes or for FR4.4. Only a recruiter cancels or reschedules an interview; an interviewer calling either answers 403. A cancellation reason is optional (up to 500 characters, NFR14); when given it is recorded with the cancellation in the audit trail. [Q22, Q26]
- **FR5.5** Rescheduling a Scheduled interview (new times or interviewer) repeats every check in FR5.1–FR5.3, ignoring the interview's own old slot; on failure the interview keeps its old times.
  - AC: Given an interview 10:00–11:00 and another for the same interviewer 11:00–12:00, When the first is rescheduled to 10:30–11:30, Then 409 and it stays 10:00–11:00.
- **FR5.6** An interviewer sees only their own interviews (others answer 404) and marks a Scheduled interview Completed with a short note, only at or after its scheduled end time; earlier answers 409. They make no pipeline moves. [Q15, Q22]
  - AC: Given an interview ending 11:00 Dhaka time, When the interviewer marks it completed at 10:59, Then 409; at 11:00, Then Completed.

### FR6 — Offer letters from clauses (brief 06)

- **FR6.1** A minimal seeded clause catalogue holds three groups: common clauses (every offer), permanent-only clauses and contract-only clauses. The only condition is the employment type. There is no configurable rule engine. [Q8, Q9]
- **FR6.2** A recruiter creates an offer for an application at step Offer. The offer takes the job's current salary and employment type, and the letter is built from the common clauses plus the clauses of that employment type only.
  - AC: Given a contract job, When an offer is built, Then the letter contains no permanent-only clause.
  - AC: Given a permanent job, When an offer is built, Then the letter contains no contract-only clause.
- **FR6.3** When the job's current salary or employment type differs from the application's snapshot, the recruiter is shown an explicit warning naming the difference before sending. [Q5]
- **FR6.4** Offer states: Draft → Sent → Accepted / Declined / Expired / Withdrawn. The recruiter records the candidate's response (no candidate accounts, no email). [Q10]
- **FR6.5** Each offer has an expiry date (Dhaka). An offer cannot be sent with an expiry date before today in Dhaka time (422 naming `expires_on`). A Sent offer is Expired from 00:00 Dhaka time on the day after its expiry date and can no longer be accepted. An Accepted offer does not expire; it keeps its reservation until the applicant is Hired or the offer is withdrawn. [Q12, Q24, Q26]
  - AC: Given today is 10 June in Dhaka, When the recruiter sends an offer expiring 9 June, Then 422 naming `expires_on`; expiring 10 June, Then it is sent.
- **FR6.6** Sent and Accepted offers reserve an opening; Draft does not. Hired applicants plus Sent and Accepted offers never exceed the job's openings; an Accepted offer whose applicant becomes Hired counts once, not twice. Declined, Expired and Withdrawn offers release their opening. [Q7, Q11]
  - AC: Given a job with 2 openings, 1 hired and 1 Sent offer, When the recruiter sends a third offer, Then 409 and no offer is sent.
  - AC: Given that Sent offer is Declined, When the recruiter sends another offer, Then it succeeds.
  - AC: Given 1 remaining opening and two send requests at the same moment, Then exactly one succeeds.
- **FR6.7** One open (Draft, Sent or Accepted) offer per application at a time.
- **FR6.8** The offer letter can be viewed and printed with Bangla and English names and text rendered correctly.

### FR7 — Sign-in and access control

- **FR7.1** Recruiters and interviewers sign in with email and password; passwords are stored hashed. Job seekers never sign in. [Q1]
- **FR7.2** Every non-public route is checked on the server: no sign-in answers 401; a signed-in user calling an action outside their role answers 403.
  - AC: Given an interviewer, When they call the move-applicant endpoint, Then 403.
- **FR7.3** An interviewer asking for another interviewer's interview, or any record outside their own interviews, gets 404.

### FR8 — Seed data and first run

- **FR8.1** Migrations create the schema; invented seed data lets the app be tried at once: at least one recruiter, two interviewers, the clause catalogue, published and closed jobs (including a Bangla title), and applications at several steps.

## Non-Functional Requirements

- **NFR1 Input validation and errors** — Every input is checked on the server. Errors answer 422 naming each bad field, or 401, 403, 404 or 409, with a consistent JSON error body; never a crash or a stack trace.
- **NFR2 Time** — All instants are stored in UTC; dates and deadlines are judged in Dhaka time (UTC+6, no daylight saving); times are shown in Dhaka time.
- **NFR3 Working days** — Friday and Saturday are the weekend; any working-day calculation counts Sunday to Thursday only. Applied by FR5.3 (no interview touches Friday or Saturday, Dhaka time); verified by FR5.3's acceptance criteria. Deadlines and offer expiry are calendar dates and are not shifted by weekends (brief 01 states the deadline as a date).
- **NFR14 Input limits** — Text fields have length limits, checked on the server with 422 naming the field: full name 1–150 characters; email up to 254; job title 1–150; department and location 1–100; job description 1–10,000; move or cancel reason 1–500; interview note up to 1,000; search keyword up to 100. Lengths count Unicode characters, so Bangla text is not cut short. [Q25]
- **NFR4 Bangla support** — Names, job text, offer letters and search work in Bangla and English from saving to printing (UTF-8 end to end, Unicode-normalised comparison).
- **NFR5 Security** — Passwords hashed with a slow adaptive algorithm; queries parameterised; output escaped for HTML; uploaded files stored outside the web root under generated names, never executed; per-object authorisation on every read and write; no secret in the repository (`.env.example` only).
- **NFR6 Privacy in logs** — Logs never hold passwords, tokens, CV contents or personal data (names, emails).
- **NFR7 Concurrency** — Duplicate applications, interview clashes, offer limits and pipeline moves stay correct under simultaneous requests (database constraints or locking, not only application checks).
- **NFR8 Paging** — Every list that can grow is paged with a stated maximum page size.
- **NFR9 Performance** — Withdrawn. No performance benchmark is set: neither the brief nor an approved decision states one. The ID is kept so traceability keys stay stable.
- **NFR10 API contract** — The REST API is described by a committed OpenAPI document that matches every endpoint.
- **NFR11 Usability and accessibility** — Public pages work on a phone (from 360 px wide); loading, empty and error states are shown, never a blank page; every function works by keyboard; labels are real; status is never shown by colour alone.
- **NFR12 Run and test** — The system starts with one command and the whole test suite runs with one command, writing coverage per part; API ≥ 80% and web ≥ 65% line coverage. [team-practices]
- **NFR13 Code quality** — Zero linter errors with no rule switched off; function complexity ≤ 15; under 5% duplication; dependencies with no known high or critical vulnerabilities. [team-practices]

## Constraints

- Deliverable: REST API with a database, public job pages, one recruiter screen (brief).
- Tech stack not yet chosen; decided at the architecture stage and recorded in the SRS.
- Local run only; no hosted environment or hosted CI. [team-practices]
- Commit, document and testing rules from the assignment apply (see team practices and project rules).

## Assumptions

- **A1** Currency is BDT, stored as integer amounts (no floating point). [Q19]
- **A2** Dhaka time has no daylight saving, so UTC+6 holds all year.
- **A3** Public holidays are not modelled; only the Friday–Saturday weekend applies, because the brief names no holiday calendar.
- **A4** A CV is stored as uploaded; the system does not parse or preview its contents, because the brief only requires a real PDF or DOCX of at most 5 MB.
- **A5** One company (Acme Digital); no multi-tenancy.
- **A6** Departments and locations are free-text fields on the job, offered as filter values from existing published jobs, because the brief names no catalogue for them.
- **A7** Clause wording in the seed catalogue is invented sample text, not legal advice.

## Out of Scope

From the brief: requisition approval, email, candidate accounts, scorecard templates, a Kanban board. Also excluded: employment types other than permanent and contract, a configurable rule engine for clauses, salary-threshold clauses, Admin or Hiring Manager roles, CV parsing, public-holiday calendars, an applicant phone field.

## Open Questions

- **OQ1** Tech stack, database and how concurrency rules are enforced — decided at the architecture stage (SRS).
- **OQ2** The exact clause texts in the seed catalogue — written with the offer-clause epic.
- **OQ3** Resolved: the BMAD framework lives in `_bmad/` (as the assignment requires) and `.bmad-core` is a symlink to it so BMAD 4.44.3 keeps working. The decision and its reason are recorded in the SRS.

## Sources

- Initial description: the request on record (project-2, Acme Digital recruitment system). [desc]
- The project-2 brief, `hr-question-paper-project.md` (requirements 01–06, "How it should feel to use", "You decide", "Not in scope").
- Approved business decisions [Q1]–[Q20] in `requirements-analysis-questions.md`, from the BMAD Analyst brainstorming session, and [Q21]–[Q26] from the person's revision and approval clarifications.
- Team practices: `inception/practices-discovery/team-practices.md` (testing, coverage, run and code-style rules). [team-practices]

## Assumptions & Open Questions

See **Assumptions** (A1–A7) and **Open Questions** (OQ1–OQ3) above.
