# Acme Digital Recruitment System — User Stories

BMAD agent: PO (Sarah)

Project: project-2, Recruitment. Stories for the six approved epics (`epics.md`), written for the approved personas (`personas.md`: P1 Nusrat, job seeker; P2 Tanvir, recruiter; P3 Farhana, interviewer). Every story and criterion traces to the approved requirements (`requirements.md` FR/NFR, `brd.md` BR); nothing is added to the scope.

**Conventions**
- Story IDs `US{epic}.{seq}`; acceptance criteria `AC{epic}.{seq}.{n}`, each in Given/When/Then form and each named as one test (team practice).
- Times are Dhaka time (UTC+6) unless marked UTC. "Today" in examples is Sunday 14 June 2026 in Dhaka.
- Error answers use the one error body (NFR1): 422 names the field; 409 explains the conflict.
- A few criteria test design decisions approved in `srs.md` v1.1 rather than new requirements: the applicant `version` for stale moves (FR4.8), 409 "try again" on a deadlock, refusing to lower openings below hired plus reserved (FR6.6), and audit entries for reopening and direct offer withdrawal.
- **Priority:** all stories are **Must Have**: each one implements a requirement in the approved scope, and the MVP boundary is set in Delivery Planning.
- **INVEST:** each story is a vertical slice (API, page and tests), small enough for one Unit step, testable through its criteria, and independent within its epic's order; cross-story dependencies are listed under each story.

## Story Map

| Epic | Stories | Criteria |
|---|---|---|
| 1 Foundation, sign-in and job posting | US1.1–US1.5 | 42 |
| 2 Public job pages that look after themselves | US2.1–US2.5 | 38 |
| 3 Apply once with a real CV | US3.1–US3.4 | 31 |
| 4 Applicant pipeline and recruiter screen | US4.1–US4.9 | 60 |
| 5 Interviews that never clash | US5.1–US5.6 | 51 |
| 6 Offer letters with the right terms | US6.1–US6.10 | 67 |
| **Total** | **39 stories** | **289** |

---

## Epic 1: Foundation, sign-in and job posting

### US1.1 Start and try the system with one command

As a recruiter (P2), I want the system to start with one command and already hold invented sample data, so that I can try it at once without setup work.

Traces: FR8.1, NFR12, NFR10 · Depends on: none

- **AC1.1.1** Given a fresh clone with `.env` copied from `.env.example`, when `docker compose up` is run, then the database and the app start, migrations run, and the job list page answers at `http://localhost:8000/`.
- **AC1.1.2** Given the app has started for the first time, when the database is inspected, then it holds at least one recruiter, two interviewers, the clause catalogue, published and closed jobs including one with a Bangla title, and applications at several steps.
- **AC1.1.3** Given the app has already been seeded and a recruiter has edited a seeded job, when the app is restarted, then the seed adds nothing again and the edit is kept.
- **AC1.1.4** Given the parts are installed, when `make test` is run, then every test runs and coverage reports are written for the app (Python ≥ 80%, browser JS ≥ 65%) with a Playwright report for `e2e/`.
- **AC1.1.5** Given the API, when the OpenAPI document is regenerated from the code, then it equals the committed `openapi.yaml`.
- **AC1.1.6** Given the database is running, when `GET /api/v1/health` is called, then it answers 200.
- **AC1.1.7** Given the database is stopped, when `GET /api/v1/health` is called, then it answers 503 with the error body and no details.
- **AC1.1.8** Given a fresh clone, when the README is followed, then it explains how to start the system, run the tests and sign in with the invented seed users, with no real secrets.

### US1.2 Sign in and sign out

As a recruiter or interviewer (P2, P3), I want to sign in with my email and password, so that only staff reach the recruiter screen and "My interviews".

Traces: FR7.1, NFR5, NFR6 · Depends on: US1.1

- **AC1.2.1** Given a seeded recruiter, when they sign in with the right email and password, then they are signed in and taken to the recruiter screen.
- **AC1.2.2** Given a seeded interviewer, when they sign in, then they are taken to "My interviews".
- **AC1.2.3** Given a seeded user's email with a wrong password, when sign-in is tried, then 401 with a general message that does not say which part was wrong.
- **AC1.2.4** Given an unknown email, when sign-in is tried, then 401 with the same message as for a wrong password.
- **AC1.2.5** Given the sign-in form, when it is posted without a CSRF token, then 403 and no session is created.
- **AC1.2.6** Given a signed-in user, when they sign out, then the session ends and a later call to a staff endpoint answers 401.
- **AC1.2.7** Given any sign-in attempt, when the logs are read, then they hold no password, email or name.
- **AC1.2.8** Given a seeded user, when the stored password is read from the database, then it is a slow adaptive hash, never the plain password.

### US1.3 Role and scope checks on every staff action

As a recruiter (P2), I want every staff action checked on the server, so that nobody without the right role can change hiring data.

Traces: FR7.2, FR7.3, NFR1, NFR5 · Depends on: US1.2

- **AC1.3.1** Given no one is signed in, when any staff API endpoint is called, then 401 with the error body.
- **AC1.3.2** Given a signed-out visitor, when they open `/recruiter/`, then they are sent to the sign-in page.
- **AC1.3.3** Given a signed-in interviewer, when they call a recruiter-only endpoint (for example create a job), then 403.
- **AC1.3.4** Given a signed-in recruiter, when they call an interviewer-only endpoint, then 403.
- **AC1.3.5** Given an unexpected server error, when it happens, then the answer is 500 with a generic message and a request id, never a stack trace.

### US1.4 Create and edit a draft job

As a recruiter (P2), I want to create and edit a job as a draft, so that I can prepare it before job seekers see it.

Traces: FR1.1, NFR1, NFR4, NFR8, NFR14 · Depends on: US1.3

- **AC1.4.1** Given a signed-in recruiter, when they create a job with title, description, department, location, employment type, salary range, openings and deadline, then a Draft job is saved and returned with 201.
- **AC1.4.2** Given the create form, when openings is 0, then 422 naming `openings`.
- **AC1.4.3** Given the create form, when the minimum salary is above the maximum, then 422 naming the salary field.
- **AC1.4.4** Given the create form, when employment type is anything other than permanent or contract, then 422 naming `employment_type`.
- **AC1.4.5** Given a Bangla title of exactly 150 characters, when the job is saved, then it is accepted and shown unchanged.
- **AC1.4.6** Given a title of 151 characters, when the job is saved, then 422 naming `title`.
- **AC1.4.7** Given a Draft job, when a job seeker opens its public page or searches for it, then it is not found and not listed.
- **AC1.4.8** Given a Draft job, when the recruiter edits its title, description and salary range, then the changes are saved and returned with 200.
- **AC1.4.9** Given a job edit with a description of exactly 10,000 characters, when saved, then it is saved.
- **AC1.4.10** Given a job edit with a description of 10,001 characters, when saved, then 422 naming `description`.
- **AC1.4.11** Given a job edit with a department of 101 characters, when saved, then 422 naming `department`.
- **AC1.4.12** Given a job edit with a location of 101 characters, when saved, then 422 naming `location`.
- **AC1.4.13** Given an interviewer, when they try to edit a job, then 403 and the job is unchanged.
- **AC1.4.14** Given 25 jobs, when the recruiter lists jobs with the default page size of 20, then 20 are shown with the total count of 25.
- **AC1.4.15** Given a page size of 101, when the recruiter lists jobs, then 422 naming `page_size`.
- **AC1.4.16** Given no jobs exist, when the recruiter opens the jobs panel, then a "no jobs yet" message with the create action is shown.

### US1.5 Publish a job

As a recruiter (P2), I want to publish a draft job, so that job seekers can find it and apply.

Traces: FR1.1, BR19 · Depends on: US1.4

- **AC1.5.1** Given a Draft job with deadline 14 June (today), when the recruiter publishes it, then it becomes Published with a published time and appears in the public list.
- **AC1.5.2** Given a Draft job with deadline 13 June (yesterday), when the recruiter publishes it, then 422 naming `deadline` and it stays Draft.
- **AC1.5.3** Given a Published job, when the recruiter changes its deadline to a past date, then 422 naming `deadline` and the old deadline stays.
- **AC1.5.4** Given a Published job, when the recruiter publishes it again, then 409 and nothing changes.
- **AC1.5.5** Given a signed-in interviewer, when they try to publish a job, then 403 and it stays Draft.

---

## Epic 2: Public job pages that look after themselves

### US2.1 Browse open jobs

As a job seeker (P1), I want to see a paged list of open jobs, newest first, so that I can find current openings quickly on my phone.

Traces: FR2.1, NFR8, NFR11 · Depends on: US1.5

- **AC2.1.1** Given published open jobs, when the job list is opened, then only published, open jobs are listed.
- **AC2.1.2** Given 25 open jobs and the default page size of 20, when page 2 is requested, then 5 jobs are shown and the total count is 25.
- **AC2.1.3** Given a page size of 101 (above the maximum of 100), when the list is requested, then 422 naming `page_size`.
- **AC2.1.4** Given page 0, when the list is requested, then 422 naming `page`.
- **AC2.1.5** Given no open jobs, when the list is opened, then an empty state message is shown, not a blank page.
- **AC2.1.6** Given a 360 px wide screen, when the list is opened, then every job's title, location and deadline are readable without sideways scrolling.
- **AC2.1.7** Given a keyboard user, when they tab through the list, then every job link and the pager are reachable and usable.
- **AC2.1.8** Given JavaScript is turned off in the browser, when the job list is opened, then the jobs, filters and pager are shown and usable (the page is complete when it arrives, so there is no blank loading state).
- **AC2.1.9** Given the server answers 500, when the list is requested, then an error page with a plain message is shown, not a blank page or a stack trace.
- **AC2.1.10** Given published jobs with the same published time, when the list is opened, then they are ordered newest first and ties are broken by id, so the order never changes between reloads.

### US2.2 Search and filter jobs

As a job seeker (P1), I want to search by keyword and filter by department, location, type and salary, so that I see only jobs that suit me.

Traces: FR2.2, FR2.3, FR2.4, FR2.5, NFR4, NFR14 · Depends on: US2.1

- **AC2.2.1** Given jobs in several departments, when the job seeker filters by department and location, then only jobs matching both are listed.
- **AC2.2.2** Given a job with salary 40,000–60,000 BDT, when the search range is 55,000–80,000, then the job is listed (the ranges overlap).
- **AC2.2.3** Given the same job, when the search range is 61,000–80,000, then the job is not listed.
- **AC2.2.4** Given a job titled in Bangla, when the job seeker searches a Bangla word from its title, then the job is listed.
- **AC2.2.5** Given an English job title, when the keyword differs only in letter case, then the job is listed.
- **AC2.2.6** Given the keyword `%' OR 1=1 --`, when searched, then it is treated as plain text, no error occurs and no unrelated jobs are listed.
- **AC2.2.7** Given a minimum salary above the maximum, when searched, then 422 naming the salary field.
- **AC2.2.8** Given an unknown employment type, when searched, then 422 naming `employment_type`.
- **AC2.2.9** Given a keyword of 101 characters, when searched, then 422 naming the keyword field.

### US2.3 Share a search and read a job

As a job seeker (P1), I want my search to live in the link and each job to have its own page, so that I can share or bookmark it and see clearly whether I can still apply.

Traces: FR2.6, FR2.7, NFR11, NFR5 · Depends on: US2.2; AC2.3.5 runs once US6.9 exists (a job becomes full only through hiring)

- **AC2.3.1** Given a search with filters, sort and page, when the link is copied and opened in a new browser, then the same results are shown.
- **AC2.3.2** Given a search results page, when it is reloaded, then the filters stay filled in and the results are the same.
- **AC2.3.3** Given an open job, when its page is opened, then all its details and the apply form are shown.
- **AC2.3.4** Given a closed job, when its page is opened, then a notice at the top says it is closed and no apply button is shown.
- **AC2.3.5** Given a full job (hired equals openings), when its page is opened, then a notice says it is full and no apply button is shown.
- **AC2.3.6** Given a closed job's page, when the notice is read, then its meaning is given in words, not by colour alone.
- **AC2.3.7** Given a job description containing `<script>alert(1)</script>`, when its page is opened, then the text is shown as plain text and no script runs.
- **AC2.3.8** Given an unknown or draft job id, when its page is opened, then a 404 page with a link back to the job list is shown.

### US2.4 Jobs close at the Dhaka-time deadline

As a job seeker (P1), I want a job to accept applications until the very end of its deadline date in Dhaka, so that I am never refused early.

Traces: FR1.2, FR1.4, FR1.7, BR1, BR19, NFR2 · Depends on: US2.1; AC2.4.5 runs once US4.2 exists

- **AC2.4.1** Given a job with deadline 14 June, when an application arrives at 23:59:59 Dhaka time on 14 June (17:59:59 UTC), then it is accepted.
- **AC2.4.2** Given the same job, when an application arrives at 00:00:00 Dhaka time on 15 June (18:00:00 UTC on 14 June), then 409 and the job shows as closed.
- **AC2.4.3** Given the same job, when it is read at 17:59 UTC on 14 June, then it is shown as open (no early close).
- **AC2.4.4** Given no background job has run, when the job is read after the deadline instant, then it is shown as closed and left out of the public list.
- **AC2.4.5** Given a job that has closed at its deadline with applicants in the pipeline, when the recruiter moves those applicants, then the moves are allowed as before.

### US2.5 Reopen a closed job

As a recruiter (P2), I want to reopen a closed job with a new deadline when openings remain, so that I can keep hiring for it.

Traces: FR1.5, FR1.3, BR3 · Depends on: US2.4; AC2.5.3 runs once US6.9 exists

- **AC2.5.1** Given a job closed at its deadline with 2 openings and 0 hired, when the recruiter reopens it with deadline 20 June, then it is Published and open again.
- **AC2.5.2** Given the same job, when it is reopened with deadline 13 June (past), then 422 naming `deadline` and it stays closed.
- **AC2.5.3** Given a job with 1 opening and 1 hired, when the recruiter tries to reopen it, then 422 naming `openings` and it stays closed.
- **AC2.5.4** Given a job reopened today, when a job seeker applies before the new deadline ends, then the application is accepted.
- **AC2.5.5** Given an interviewer, when they call reopen, then 403.
- **AC2.5.6** Given a closed job, when it is reopened, then the reopening is recorded in the audit trail with who and when.

---

## Epic 3: Apply once with a real CV

### US3.1 Apply to an open job

As a job seeker (P1), I want to apply with my name, email and CV, so that the recruiter can consider me.

Traces: FR3.1, FR3.6, FR3.7, BR12, BR21, NFR4, NFR14 · Depends on: US2.3

- **AC3.1.1** Given an open job, when a job seeker submits a full name, an email and a real PDF CV, then 201 and the application is at step Applied.
- **AC3.1.2** Given the job's salary 40,000–60,000 and type permanent, when the application is saved, then it keeps that salary range and type as its snapshot.
- **AC3.1.3** Given the snapshot was taken, when the recruiter later changes the job's salary or type, then the application's snapshot is unchanged.
- **AC3.1.4** Given a Bangla full name, when the application is saved and shown to the recruiter, then the name is unchanged.
- **AC3.1.5** Given the apply form, when it is inspected, then it asks only for full name, email and CV (no phone field).
- **AC3.1.6** Given an empty full name, when submitted, then 422 naming `full_name`.
- **AC3.1.7** Given a full name of 151 characters, when submitted, then 422 naming `full_name`.
- **AC3.1.8** Given an email without an `@`, when submitted, then 422 naming `email`.
- **AC3.1.9** Given the apply request has no CSRF token, when submitted, then 403 and no application is saved.
- **AC3.1.10** Given an email of 255 characters, when submitted, then 422 naming `email`.

### US3.2 Apply only once per job

As a recruiter (P2), I want each person to apply only once to a job, so that I never handle duplicates.

Traces: FR3.2, BR4, NFR7 · Depends on: US3.1; AC3.2.2 and AC3.2.3 run once US4.4 and US4.5 exist

- **AC3.2.1** Given an application from `nusrat@example.com`, when `Nusrat@Example.com ` (different case, trailing space) applies to the same job, then 409 and no second application exists.
- **AC3.2.2** Given an applicant who was Rejected, when they apply to the same job again, then 409.
- **AC3.2.3** Given an applicant who Withdrew, when they apply to the same job again, then 409.
- **AC3.2.4** Given an application to job A, when the same person applies to job B, then it is accepted.
- **AC3.2.5** Given two identical applications arriving at the same moment, when both are processed, then exactly one is saved and the other answers 409.
- **AC3.2.6** Given a refused duplicate, when the CV storage is checked, then no file was left behind for it.

### US3.3 Only a real PDF or DOCX of at most 5 MB

As a recruiter (P2), I want CVs to be genuine PDF or DOCX files of a sensible size, so that every CV I open is readable and safe to store.

Traces: FR3.3, FR3.4, BR5, NFR5 · Depends on: US3.1

- **AC3.3.1** Given a real DOCX CV, when submitted, then it is accepted.
- **AC3.3.2** Given a PNG image renamed to `cv.pdf`, when submitted, then 422 naming `cv`.
- **AC3.3.3** Given a text file that starts with `%PDF-` but is not a PDF, when submitted, then 422 naming `cv`.
- **AC3.3.4** Given an XLSX file renamed to `cv.docx`, when submitted, then 422 naming `cv`.
- **AC3.3.5** Given an empty file, when submitted, then 422 naming `cv`.
- **AC3.3.6** Given a PDF of exactly 5 × 1024 × 1024 bytes, when submitted, then it is accepted.
- **AC3.3.7** Given a PDF of 5 × 1024 × 1024 + 1 bytes, when submitted, then 422 naming `cv`.
- **AC3.3.8** Given an accepted CV, when the public site is searched for its file, then it cannot be reached by any public URL.

### US3.4 Never lose my answers

As a job seeker (P1), I want the form to check my CV before upload and keep my answers when anything fails, so that I never have to type everything again.

Traces: FR3.5, NFR11 · Depends on: US3.3

- **AC3.4.1** Given a 6 MB file chosen in the browser, when the form is submitted, then a message beside the CV field says it must be 5 MB or smaller, and nothing is uploaded.
- **AC3.4.2** Given a `.jpg` file chosen, when the form is submitted, then a message beside the CV field asks for PDF or DOCX.
- **AC3.4.3** Given the server refuses the CV (a renamed file passed the browser check), when the error returns, then the name and email typed are still in the form and the message is beside the CV field.
- **AC3.4.4** Given the server answers 409 for a duplicate, when the error returns, then the answers are kept and the message explains the person has already applied.
- **AC3.4.5** Given an error message, when a keyboard user is on the form, then focus moves to the first field in error and the message is linked to it.
- **AC3.4.6** Given a successful application, when it completes, then a confirmation is shown on the job page.
- **AC3.4.7** Given the form is being sent, when the job seeker waits, then the submit button shows a sending state and cannot be pressed twice.

---

## Epic 4: Applicant pipeline and recruiter screen

### US4.1 See every applicant on one screen

As a recruiter (P2), I want one screen listing every applicant across jobs with counts per step, so that I always know who is where.

Traces: FR4.9, NFR8, NFR11 · Depends on: US3.1

- **AC4.1.1** Given applicants on several jobs, when the recruiter opens the applicants panel, then every applicant is listed with name, job, step and applied date, paged.
- **AC4.1.2** Given applicants at several steps, when the panel is opened, then the count for each step (Applied, Screening, Interview, Offer, Hired, Rejected, Withdrawn) is shown and adds up to the total.
- **AC4.1.3** Given a filter by job and step, when applied, then only matching applicants are listed and the filter is kept in the link.
- **AC4.1.4** Given a sort by applied date, when chosen, then the order is by that date with a stable tiebreaker.
- **AC4.1.5** Given an applicant at Screening, when their row is shown, then only the moves allowed from Screening are offered.
- **AC4.1.6** Given an applicant at Hired or Withdrawn, when their row is shown, then no move is offered.
- **AC4.1.7** Given no applicants match the filter, when the panel is shown, then an empty state message is shown.
- **AC4.1.8** Given a page size of 101, when the applicants list is requested, then 422 naming `page_size`.
- **AC4.1.9** Given more applicants than one page, when the recruiter moves to the next page, then the next applicants are shown and the filters are kept.
- **AC4.1.10** Given a move dialog is sending, when the recruiter waits, then the dialog shows a sending state and its buttons cannot be pressed twice.
- **AC4.1.11** Given the server answers 500 to a move, when the error returns, then the dialog shows a plain error message and the applicant's row is unchanged.
- **AC4.1.12** Given the applicants panel is loading after a filter change, when the recruiter waits, then a loading message is shown in the panel and the old rows are not shown as current.
- **AC4.1.13** Given the server answers 500 when the applicants panel loads, when it is shown, then a plain error message is shown, not a blank panel.

### US4.2 Move an applicant forward one step

As a recruiter (P2), I want to move an applicant forward one step at a time, so that each applicant follows the agreed process.

Traces: FR4.1, FR4.2, BR6 · Depends on: US4.1

- **AC4.2.1** Given an applicant at Applied, when the recruiter moves them to Screening, then the step is Screening.
- **AC4.2.2** Given an applicant at Screening, when moved to Interview, then the step is Interview.
- **AC4.2.3** Given an applicant at Applied, when moved straight to Interview (skipping Screening), then 409 naming the current step and the allowed moves, and the step stays Applied.
- **AC4.2.4** Given an applicant at Applied, when moved to Hired, then 409 and the step stays Applied.
- **AC4.2.5** Given a forward move, when it succeeds, then no reason is required.
- **AC4.2.6** Given a forward move with an optional reason, when it succeeds, then the reason is recorded with the move.

### US4.3 Move an applicant back one step with a reason

As a recruiter (P2), I want to move an applicant back one step when I made a mistake, explaining why, so that corrections are possible and explained.

Traces: FR4.2, FR4.3, BR6, NFR14 · Depends on: US4.2; AC4.3.6 runs once US5.1 exists

- **AC4.3.1** Given an applicant at Screening, when moved back to Applied with a reason, then the step is Applied.
- **AC4.3.2** Given an applicant at Screening, when moved back to Applied without a reason, then 422 naming `reason` and the step stays Screening.
- **AC4.3.3** Given an applicant at Interview, when moved back two steps to Applied, then 409 and the step stays Interview.
- **AC4.3.4** Given a reason of 501 characters, when the back move is sent, then 422 naming `reason`.
- **AC4.3.5** Given a Bangla reason, when the move succeeds, then the history shows the reason unchanged.
- **AC4.3.6** Given an applicant at Interview with a Scheduled interview, when moved back to Screening with a reason, then the Scheduled interview is cancelled and the cancellation is audited (see US5.6).

### US4.4 Reject an applicant and undo a rejection

As a recruiter (P2), I want to reject an applicant from any active step and undo a mistaken rejection, so that decisions are quick but recoverable.

Traces: FR4.2, BR6 · Depends on: US4.2; AC4.4.2 runs once US5.6 exists

- **AC4.4.1** Given an applicant at Applied, Screening or Interview, when the recruiter rejects them, then the step is Rejected and the step they came from is remembered.
- **AC4.4.2** Given an applicant at Offer, when the recruiter rejects them, then the step is Rejected and Offer is remembered as the step they came from.
- **AC4.4.3** Given an applicant rejected from Screening, when the recruiter undoes the rejection with a reason, then the step is Screening again.
- **AC4.4.4** Given an applicant rejected from Screening, when the undo targets Interview instead, then 409 naming the only allowed move.
- **AC4.4.5** Given a rejected applicant, when the undo is sent without a reason, then 422 naming `reason`.
- **AC4.4.6** Given an applicant at Hired, when the recruiter tries to reject them, then 409 and the step stays Hired.
- **AC4.4.7** Given a rejected applicant, when they are moved anywhere other than back to their earlier step, then 409.

### US4.5 Record a withdrawal

As a recruiter (P2), I want to record that an applicant withdrew, with the reason, so that the pipeline reflects reality and the record is final.

Traces: FR4.2, BR6 (Q16) · Depends on: US4.2

- **AC4.5.1** Given an applicant at any active step, when the recruiter records a withdrawal with a reason, then the step is Withdrawn.
- **AC4.5.2** Given the same move without a reason, when sent, then 422 naming `reason`.
- **AC4.5.3** Given a Withdrawn applicant, when any move is tried, then 409 and the step stays Withdrawn.
- **AC4.5.4** Given a Rejected applicant, when a withdrawal is recorded, then 409 (only active steps can be withdrawn).
- **AC4.5.5** Given a withdrawal, when the history is read, then it shows who recorded it, when and the reason.

### US4.6 Refused moves explain what is allowed

As a recruiter (P2), I want a refused move to tell me the current step and the moves I can make, so that I can correct my action at once.

Traces: FR4.3, NFR1 · Depends on: US4.2

- **AC4.6.1** Given any move not in the allowed list, when sent, then 409 with the current step and the list of allowed moves in the body.
- **AC4.6.2** Given an unknown target step, when sent, then 422 naming `to_step`.
- **AC4.6.3** Given a refused move, when the applicant is read again, then nothing about them has changed and no history entry was added.
- **AC4.6.4** Given a refused move in the recruiter screen, when the message is shown, then it is beside the move control and the dialog stays open.
- **AC4.6.5** Given an applicant at Interview with no completed interview, when moved to Offer, then 409 explaining a completed interview is needed (opens in US5.6).
- **AC4.6.6** Given an applicant at Offer with no Accepted offer, when moved to Hired, then 409 explaining an accepted offer is needed (opens in US6.9).

### US4.7 Read a pipeline history that cannot be changed

As a recruiter (P2), I want every move recorded with who, when, from, to and why, so that I can always explain how an applicant got where they are.

Traces: FR4.7, BR7, NFR2, NFR8, NFR11 · Depends on: US4.2

- **AC4.7.1** Given three moves on an applicant, when the history is opened, then it lists all three in order with recruiter, time, from step, to step and reason.
- **AC4.7.2** Given a move, when its time is stored, then it is stored in UTC and shown in Dhaka time.
- **AC4.7.3** Given the API, when an update or delete of a history entry is attempted, then no endpoint allows it (405 for the wrong method).
- **AC4.7.4** Given the model, when code tries to edit or delete a saved history entry, then it is refused.
- **AC4.7.5** Given an interviewer, when they request an applicant's history, then 403.
- **AC4.7.6** Given an applicant with more history entries than one page, when the history is opened, then it is paged with a maximum of 100 entries per page.
- **AC4.7.7** Given an applicant with no moves yet, when the history is opened, then it says no moves have been made.

### US4.8 Simultaneous moves stay correct

As a recruiter (P2), I want two recruiters moving the same applicant at once to end up with one clear result, so that the pipeline never gets into an impossible state.

Traces: FR4.8, NFR7 · Depends on: US4.2

- **AC4.8.1** Given an applicant at Screening seen by two recruiters, when both send a move at the same moment with the same version, then exactly one move succeeds and the other answers 409.
- **AC4.8.2** Given the stale request answered 409, when its body is read, then it gives the applicant's current step and allowed moves.
- **AC4.8.3** Given the two requests, when the history is read, then exactly one move is recorded.
- **AC4.8.4** Given a move sent with an older version, when processed, then 409 even if the move itself would be allowed.
- **AC4.8.5** Given a database deadlock or lock timeout during a move, when it happens, then nothing changes and the answer is 409 asking to try again.

### US4.9 Open an applicant's CV

As a recruiter (P2), I want to open an applicant's CV from the screen, so that I can judge them, while nobody else can reach it.

Traces: FR4.9, NFR5, FR7.3 · Depends on: US4.1

- **AC4.9.1** Given a signed-in recruiter, when they open an applicant's CV, then the file downloads as an attachment with its original name.
- **AC4.9.2** Given no one is signed in, when the CV endpoint is called, then 401.
- **AC4.9.3** Given a signed-in interviewer, when the CV endpoint is called, then 403.
- **AC4.9.4** Given an unknown application id, when the CV is requested, then 404.
- **AC4.9.5** Given the stored file name, when inspected, then it is a generated name, not the uploaded name.

---

## Epic 5: Interviews that never clash

### US5.1 Schedule an interview

As a recruiter (P2), I want to schedule an interview with one interviewer at a Dhaka time, so that the applicant and interviewer know when to meet.

Traces: FR5.1, NFR2, NFR8 · Depends on: US4.2

- **AC5.1.1** Given an applicant at Interview, when the recruiter schedules Monday 15 June 10:00–11:00 with Farhana, then 201 and the interview is Scheduled, stored as 04:00–05:00 UTC and shown as 10:00–11:00.
- **AC5.1.2** Given an applicant at Screening, when an interview is scheduled, then 409 (the applicant must be at Interview).
- **AC5.1.3** Given an end time equal to or before the start time, when scheduled, then 422 naming `ends_at`.
- **AC5.1.4** Given a user who is not an interviewer chosen as the interviewer, when scheduled, then 422 naming `interviewer`.
- **AC5.1.5** Given an interviewer calling the schedule endpoint, when sent, then 403.
- **AC5.1.6** Given more interviews than one page, when the recruiter lists interviews, then they are paged with the total count.
- **AC5.1.7** Given a page size of 101, when the interviews list is requested, then 422 naming `page_size`.

### US5.2 No clashes for an interviewer or an applicant

As a recruiter (P2), I want the system to refuse overlapping interviews, so that nobody is double-booked.

Traces: FR5.2, BR9, NFR7 · Depends on: US5.1

- **AC5.2.1** Given Farhana booked 10:00–11:00, when she is booked 11:00–12:00, then it is accepted (back-to-back).
- **AC5.2.2** Given Farhana booked 10:00–11:00, when she is booked 10:30–11:30, then 409 naming the clash.
- **AC5.2.3** Given an applicant booked 10:00–11:00, when another interview for the same applicant is booked 10:30–11:00 with a different interviewer, then 409.
- **AC5.2.4** Given an applicant who applied to two jobs with the same email in different letter case, when interviews for both applications overlap, then the second answers 409.
- **AC5.2.5** Given a cancelled interview 10:00–11:00, when the same slot is booked again, then it is accepted.
- **AC5.2.6** Given two clashing bookings submitted at the same moment, when both are processed, then exactly one succeeds and the other answers 409.

### US5.3 No interviews on Friday or Saturday

As a recruiter (P2), I want weekend bookings refused, so that interviews fall only on working days.

Traces: FR5.3, NFR3, BR15 · Depends on: US5.1

- **AC5.3.1** Given a booking Thursday 23:30 to Friday 00:30 Dhaka time, when scheduled, then 422 naming `ends_at`.
- **AC5.3.2** Given a booking Sunday 10:00–11:00, when scheduled, then it is accepted.
- **AC5.3.3** Given a booking Saturday 23:00–23:59 Dhaka time (Saturday 17:00 UTC), when scheduled, then 422 naming `starts_at`.
- **AC5.3.4** Given a booking Thursday 22:00–23:59, when scheduled, then it is accepted.
- **AC5.3.5** Given a booking Friday 10:00–11:00, when scheduled, then 422 naming `starts_at`.
- **AC5.3.6** Given a booking Thursday 23:00 to Friday 00:00 exactly, when scheduled, then it is accepted (the end is not part of the interview).
- **AC5.3.7** Given a booking Saturday 23:30 to Sunday 00:30, when scheduled, then 422 naming `starts_at`.

### US5.4 Reschedule or cancel an interview

As a recruiter (P2), I want to reschedule or cancel an interview, so that plans can change without breaking the rules.

Traces: FR5.4, FR5.5, BR18, BR22, NFR14, NFR11 · Depends on: US5.2, US5.3

- **AC5.4.1** Given a Scheduled interview, when the recruiter moves it to a free working-day slot, then it is updated and the change is audited.
- **AC5.4.2** Given an interview 10:00–11:00 and another for the same interviewer 11:00–12:00, when the first is rescheduled to 10:30–11:30, then 409 and it stays 10:00–11:00.
- **AC5.4.3** Given an interview 10:00–11:00, when it is rescheduled to 10:30–11:30 with no other booking, then it is accepted (its own old slot is ignored).
- **AC5.4.4** Given a reschedule to Friday 10:00–11:00, when sent, then 422 naming `starts_at` and the old times stay.
- **AC5.4.5** Given a Scheduled interview, when it is rescheduled to another interviewer who is busy at that time, then 409 and the original interviewer stays.
- **AC5.4.6** Given a Scheduled interview, when the recruiter cancels it without a reason, then it is Cancelled.
- **AC5.4.7** Given a Scheduled interview, when the recruiter cancels it with a reason, then it is Cancelled and the reason is recorded in the audit trail.
- **AC5.4.8** Given a cancel reason of 501 characters, when sent, then 422 naming `reason`.
- **AC5.4.9** Given an interviewer, when they try to cancel or reschedule, then 403.
- **AC5.4.10** Given a Completed or Cancelled interview, when a reschedule or cancel is tried, then 409.
- **AC5.4.11** Given no interviews are scheduled, when the recruiter opens the interviews panel, then a "no interviews" message is shown.
- **AC5.4.12** Given the interviews panel is loading, when the recruiter waits, then a loading message is shown in the panel.
- **AC5.4.13** Given the server answers 500 when the interviews panel loads, when it is shown, then a plain error message is shown, not a blank panel.

### US5.5 See and complete my interviews

As an interviewer (P3), I want to see only my own interviews and mark each completed with a short note after it ends, so that the recruiter knows it took place.

Traces: FR5.6, FR7.3, BR14, NFR8, NFR11, NFR14 · Depends on: US5.1

- **AC5.5.1** Given Farhana with two interviews and another interviewer with one, when Farhana opens "My interviews", then she sees only her two, in Dhaka time.
- **AC5.5.2** Given another interviewer's interview id, when Farhana requests it, then 404.
- **AC5.5.3** Given an interview ending 11:00, when Farhana marks it completed at 10:59, then 409 and it stays Scheduled.
- **AC5.5.4** Given the same interview, when Farhana marks it completed at 11:00 with a note, then it is Completed.
- **AC5.5.5** Given a note of 1,001 characters, when completing, then 422 naming `note`.
- **AC5.5.6** Given a Cancelled interview, when Farhana tries to complete it, then 409.
- **AC5.5.7** Given Farhana signed in, when she calls any pipeline move, then 403.
- **AC5.5.8** Given "My interviews" on a 360 px screen, when opened, then every interview and its Complete action are readable and keyboard-usable.
- **AC5.5.9** Given Farhana has no interviews, when she opens "My interviews", then an empty state message is shown.
- **AC5.5.10** Given more of her interviews than one page, when she opens "My interviews", then they are paged with the total count.
- **AC5.5.11** Given a page size of 101, when "My interviews" is requested, then 422 naming `page_size`.
- **AC5.5.12** Given the server answers 500 when "My interviews" loads, when it is shown, then a plain error message is shown, not a blank page.

### US5.6 Interview results drive the pipeline

As a recruiter (P2), I want an applicant to reach Offer only after a completed interview, and their pending interviews cancelled when they leave the Interview step, so that the pipeline and the calendar agree.

Traces: FR4.4, FR4.11, BR8 · Depends on: US5.5, US4.2

- **AC5.6.1** Given an applicant at Interview with one Completed interview, when moved to Offer, then it succeeds.
- **AC5.6.2** Given an applicant at Interview with only a Cancelled interview, when moved to Offer, then 409.
- **AC5.6.3** Given an applicant at Interview with a Completed and a Scheduled interview, when moved to Offer, then the Scheduled one is cancelled and the cancellation is audited.
- **AC5.6.4** Given an applicant at Interview with a Scheduled interview, when rejected, then the interview is cancelled and the slot is free.
- **AC5.6.5** Given an applicant at Interview with a Scheduled interview, when a withdrawal is recorded, then the interview is cancelled.
- **AC5.6.6** Given a Completed interview, when the applicant leaves Interview, then the Completed interview stays Completed.

---

## Epic 6: Offer letters with the right terms

### US6.1 Create an offer from the right clauses

As a recruiter (P2), I want to create an offer that takes the job's current terms and the clauses for its employment type, so that every letter is correct without manual editing.

Traces: FR6.1, FR6.2, BR10, NFR11 · Depends on: US5.6

- **AC6.1.1** Given an applicant at Offer for a permanent job, when the recruiter creates an offer, then it is a Draft with the job's current salary and employment type.
- **AC6.1.2** Given a contract job, when an offer is created, then the letter contains no permanent-only clause.
- **AC6.1.3** Given a permanent job, when an offer is created, then the letter contains no contract-only clause.
- **AC6.1.4** Given an applicant at Interview, when an offer is created, then 409 (the applicant must be at Offer).
- **AC6.1.5** Given an offer was created, when a clause in the catalogue is later edited, then the offer's letter text is unchanged.
- **AC6.1.6** Given an interviewer, when they try to create an offer, then 403.
- **AC6.1.7** Given an applicant's offers, when the offers panel is opened with no offers, then an empty state message is shown.
- **AC6.1.8** Given an offer for a permanent job, when its letter is built, then it contains every common clause and every permanent-only clause, in catalogue order.
- **AC6.1.9** Given an applicant at Offer with no offers, when the offers panel is opened, then a "no offers yet" message is shown with the create action.
- **AC6.1.10** Given the server answers 500 when the offers panel loads, when it is shown, then a plain error message is shown, not a blank panel.

### US6.2 Warn when the job's terms changed

As a recruiter (P2), I want an explicit warning when the job's salary or type differs from what the applicant applied under, so that I send nothing by mistake.

Traces: FR6.3, FR1.6, BR12 · Depends on: US6.1

- **AC6.2.1** Given an application snapshot of 40,000–60,000 and a job now at 45,000–65,000, when the offer is created, then a warning names the salary difference with both values.
- **AC6.2.2** Given an application snapshot of permanent and a job now contract, when the offer is created, then a warning names the type difference, and the letter uses contract clauses.
- **AC6.2.3** Given no difference, when the offer is created, then no warning is shown.
- **AC6.2.4** Given a warning, when the recruiter opens the send step, then the warning is shown again before sending.
- **AC6.2.5** Given a warning, when it is shown, then it is in words and not by colour alone.

### US6.3 Send an offer with an expiry date

As a recruiter (P2), I want to send a draft offer with an expiry date, so that the candidate knows how long it stands.

Traces: FR6.4, FR6.5, BR20 · Depends on: US6.1

- **AC6.3.1** Given today is 14 June, when the recruiter sends an offer expiring 13 June, then 422 naming `expires_on` and it stays Draft.
- **AC6.3.2** Given today is 14 June, when the offer expires 14 June, then it is Sent.
- **AC6.3.3** Given a Sent offer, when the recruiter sends it again, then 409.
- **AC6.3.4** Given a Draft offer, when the recruiter changes its expiry date, then the change is saved.
- **AC6.3.5** Given a Sent offer, when the recruiter changes its expiry date, then 409.
- **AC6.3.6** Given a successful send, when the audit trail is read, then it shows who sent it and when.

### US6.4 Record the candidate's response

As a recruiter (P2), I want to record whether the candidate accepted or declined, so that the offer's state is always known.

Traces: FR6.4, FR6.5 · Depends on: US6.3

- **AC6.4.1** Given a Sent offer before its cutoff, when the recruiter records Accepted, then it is Accepted.
- **AC6.4.2** Given a Sent offer, when the recruiter records Declined, then it is Declined and its opening is free.
- **AC6.4.3** Given a Draft offer, when a response is recorded, then 409.
- **AC6.4.4** Given an Accepted or Declined offer, when another response is recorded, then 409.
- **AC6.4.5** Given an unknown response value, when sent, then 422 naming the field.
- **AC6.4.6** Given a recorded response, when the audit trail is read, then it shows who recorded it and when.

### US6.5 Offers expire at the Dhaka day boundary

As a recruiter (P2), I want a sent offer to expire at the end of its expiry date in Dhaka, so that stale offers stop holding openings.

Traces: FR6.5, FR6.6, BR11, BR20, NFR2 · Depends on: US6.4

- **AC6.5.1** Given a Sent offer expiring 14 June, when Accepted is recorded at 23:59:59 Dhaka time on 14 June, then it is Accepted.
- **AC6.5.2** Given the same offer, when Accepted is recorded at 00:00:00 Dhaka time on 15 June (18:00 UTC on 14 June), then 409 and it shows as Expired.
- **AC6.5.3** Given the same offer past its cutoff, when the offer list is read without any background job, then it shows as Expired.
- **AC6.5.4** Given an expired offer on a job with 1 opening, when another applicant's offer is sent, then it succeeds (the expired offer holds no opening).
- **AC6.5.5** Given an Accepted offer whose expiry date has passed, when read, then it is still Accepted and still holds its opening.

### US6.6 Never offer more than the openings

As a recruiter (P2), I want the system to stop me sending more offers than there are openings, also when we act at the same moment, so that we never promise a job we do not have.

Traces: FR6.6, BR11, NFR7 · Depends on: US6.3

- **AC6.6.1** Given a job with 2 openings, 1 hired and 1 Sent offer, when the recruiter sends a third offer, then 409 and it stays Draft.
- **AC6.6.2** Given that Sent offer is then Declined, when the recruiter sends the other offer, then it succeeds.
- **AC6.6.3** Given a job with 1 opening and two Draft offers, when both are sent at the same moment, then exactly one is Sent and the other answers 409.
- **AC6.6.4** Given Draft offers only, when openings are counted, then Draft offers hold no opening.
- **AC6.6.5** Given a job with 2 openings, 1 hired and 1 Sent offer, when the recruiter edits openings to 1, then 422 naming `openings` and openings stay 2.
- **AC6.6.6** Given the same job, when the recruiter edits openings to 3, then it is saved and one more offer can be sent.
- **AC6.6.7** Given an offer being sent and openings being lowered at the same moment, when both are processed, then hired plus reserved never exceeds openings.

### US6.7 One open offer per applicant

As a recruiter (P2), I want only one open offer per applicant at a time, so that a candidate never holds two competing offers for the same job.

Traces: FR6.7, NFR7, NFR8 · Depends on: US6.1

- **AC6.7.1** Given an applicant with a Draft offer, when a second offer is created, then 409.
- **AC6.7.2** Given an applicant with a Sent offer, when a second offer is created, then 409.
- **AC6.7.3** Given an applicant with an Accepted offer, when a second offer is created, then 409.
- **AC6.7.4** Given an applicant whose only offer was Declined, when a new offer is created, then it succeeds.
- **AC6.7.5** Given two create requests for the same applicant at the same moment, when processed, then exactly one Draft exists.
- **AC6.7.6** Given more offers on a job than one page, when the recruiter lists offers, then they are paged with a maximum of 100 per page.

### US6.8 View and print the offer letter

As a recruiter (P2), I want to view and print the offer letter with Bangla and English rendered correctly, so that I can hand it to the candidate.

Traces: FR6.8, NFR4, NFR11 · Depends on: US6.1

- **AC6.8.1** Given an offer for an applicant with a Bangla name, when the letter page is opened, then the name and every clause show correctly.
- **AC6.8.2** Given the letter page, when printed, then the print layout shows only the letter (no navigation) with clauses in order.
- **AC6.8.3** Given Bangla clause text, when printed, then it uses the Bangla-capable font and no characters are replaced or broken.
- **AC6.8.4** Given the letter, when read, then it shows the salary in BDT, the employment type and the expiry date in Dhaka.
- **AC6.8.5** Given a signed-in interviewer, when they open the letter page, then 403.
- **AC6.8.6** Given a signed-out visitor, when they open the letter page, then they are sent to the sign-in page.
- **AC6.8.7** Given an offer id that does not exist, when the letter page is opened, then a 404 page is shown, not a blank page.
- **AC6.8.8** Given the letter page is opened, when it is ready to print, then the whole letter is in the page as it arrives, with no loading step.

### US6.9 Hire an applicant with an accepted offer

As a recruiter (P2), I want to move an applicant with an accepted offer to Hired, so that the job fills and closes on its own when full.

Traces: FR4.5, FR1.3, BR2, BR8, BR11 · Depends on: US6.4

- **AC6.9.1** Given an applicant at Offer with an Accepted offer, when moved to Hired, then the step is Hired.
- **AC6.9.2** Given an applicant at Offer with only a Sent offer, when moved to Hired, then 409.
- **AC6.9.3** Given a job with 2 openings, 1 hired and 1 Accepted offer, when that applicant is Hired, then hired plus reserved is 2, not 3.
- **AC6.9.4** Given a job with 2 openings and 1 hired, when the second applicant is Hired, then the job is Closed and new applications answer 409.
- **AC6.9.5** Given a Hired applicant, when any move is tried, then 409.
- **AC6.9.6** Given a job closed because it is full, when the recruiter tries to reopen it, then 422 naming `openings`.

### US6.10 Open offers are withdrawn automatically

As a recruiter (P2), I want an applicant's open offer withdrawn automatically when I reject them, record their withdrawal or move them back to Interview, so that openings are freed and nothing is left inconsistent.

Traces: FR4.6, FR4.10, BR13, BR17, NFR7 · Depends on: US6.3, US4.4, US4.5

- **AC6.10.1** Given a job with 1 opening and an applicant at Offer with a Sent offer, when the recruiter rejects the applicant, then the offer is Withdrawn.
- **AC6.10.2** Given that rejection, when the reserved-opening count is read, then it is 0 (not −1 or 1).
- **AC6.10.3** Given an applicant at Offer with an Accepted offer, when a withdrawal is recorded, then the offer is Withdrawn and its opening is free.
- **AC6.10.4** Given an applicant at Offer with a Draft offer, when moved back to Interview with a reason, then the offer is Withdrawn and both events are in the audit trail.
- **AC6.10.5** Given a rejection that withdrew an offer, when the rejection is undone, then the offer stays Withdrawn.
- **AC6.10.6** Given the move and the withdrawal, when either fails, then neither is saved.
- **AC6.10.7** Given the recruiter withdraws a Sent offer directly, when done, then it is Withdrawn and its opening is free.
- **AC6.10.8** Given the rejection in AC6.10.1, when another applicant's Draft offer on that job is sent, then it succeeds because the opening is free.

---

## Deferred Test Dependencies

Stories are built in epic order. These criteria belong to an earlier story but need a later story to create their test data; each is written as a named test when that later story is built, and the earlier story is not "done" until its other criteria pass. Until then, the rule is covered at the unit level, where the data can be built directly.

| Criterion | Story | Needs | Why | Covered meanwhile by |
|---|---|---|---|---|
| AC1.1.1 | US1.1 | US2.1 | The public job list page is built in Epic 2 | Release check that the app and database start, migrations run and the health endpoint answers |
| AC1.1.2 | US1.1 | US6.1 | Closed jobs, applications and the clause catalogue exist only from Epics 2, 3, 4 and 6; each later story adds its own seed data through its own services | Seed test for the recruiter, two interviewers and published jobs including one with a Bangla title, and that a second run changes nothing |
| AC1.4.7 | US1.4 | US2.3 | The public job page and search are built in Epic 2 | Unit test that the public-visible job query excludes Draft jobs |
| AC1.5.1 | US1.5 | US2.1 | The public job list is built in Epic 2 | API test that publishing sets Published and the published time, and unit test that the public-visible job query includes it |
| AC2.3.5 | US2.3 | US6.9 | A job becomes full only when applicants are Hired | Unit test of the job-open rule with hired = openings |
| AC2.4.5 | US2.4 | US4.2 | Moves exist only from Epic 4 | Unit test that closing never blocks a move |
| AC2.5.3 | US2.5 | US6.9 | Hired applicants exist only from Epic 6 | Unit test of the reopen rule with hired = openings |
| AC3.2.2 | US3.2 | US4.4 | Rejected applicants exist only from Epic 4 | Database uniqueness test with an application set to Rejected directly |
| AC3.2.3 | US3.2 | US4.5 | Withdrawn applicants exist only from Epic 4 | Database uniqueness test with an application set to Withdrawn directly |
| AC4.3.6 | US4.3 | US5.1 | Interviews exist only from Epic 5 | Unit test that leaving Interview selects every Scheduled interview for cancellation; the back-move case itself is tested when US5.1 is built |
| AC4.4.2 | US4.4 | US5.6 | An applicant reaches Offer only after a completed interview | Unit test of `allowed_moves` from Offer |
| AC4.6.5 | US4.6 | US5.6 | The Interview → Offer rule opens in Epic 5 | Refusal tested in Epic 4; success in AC5.6.1 |
| AC4.6.6 | US4.6 | US6.9 | The Offer → Hired rule opens in Epic 6 | Refusal tested in Epic 4; success in AC6.9.1 |

---

## PO Master Checklist Results

Checklist `_bmad/checklists/po-master-checklist.md`, run by Sarah (PO) on 2026-12-11 against the requirements, BRD, PRD, SRS v1.1, personas, epics and these stories. Project type: greenfield with UI; brownfield-only items (1.2, section 7) skipped.

| Category | Status | Notes |
|---|---|---|
| 1. Project setup and initialisation | PASS | US1.1 is first: one-command start, seed data, `make test`, OpenAPI check, health endpoint, README |
| 2. Infrastructure and deployment | PASS | Migrations and seed in US1.1; local-only by team practice, no pipeline to configure; test tooling set in the SRS and proven in US1.1 |
| 3. External dependencies | PASS | No third-party services or external APIs; libraries pinned and checked in the SRS |
| 4. UI/UX | PASS | Personas approved; phone, keyboard, loading, empty and error states and words-not-colour covered (AC2.1.5–AC2.1.7, AC2.3.6, AC3.4.5, AC5.5.8, AC6.2.5); no separate front-end spec by decision |
| 5. User and agent responsibility | PASS | The person makes every commit and push and activates BMAD agents; the AI writes code and proposes commit messages only |
| 6. Feature sequencing and dependencies | PASS (corrected after review) | Each story can be built in epic order. Thirteen criteria need a later story for their test data; they are listed with the story they wait for and their interim coverage in Deferred Test Dependencies |
| 7. Risk management (brownfield) | SKIPPED | Greenfield |
| 8. MVP scope alignment | PASS | Every FR1.1–FR8.1 and every active NFR traced (`traceability.json`); NFR9 withdrawn; NFR13 deferred to Build and Test, where lint, complexity and duplication are measured; no story outside the approved scope |
| 9. Documentation and handoff | PASS | README covered by AC1.1.8; OpenAPI kept in step (AC1.1.5); SRS gives structure and standards |
| 10. Post-MVP considerations | PASS | Out-of-scope items listed in the requirements; none pulled in |

**Critical deficiencies:** none.
**Fixed during the check:** added AC1.1.8 (README), because the assignment requires run instructions and no story covered them.
**Recommendation:** QA checkpoints next; Epics 4 and 6 hold 60 and 67 criteria, the most detailed coverage as directed.
**Final decision:** APPROVED for the approval gate.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-11 | 0.1 | 39 stories drafted; PO master checklist run | Sarah (PO) |
| 2026-12-11 | 0.2 | Product-lead review findings R-01–R-03 and part of the minor findings fixed | Sarah (PO) |
| 2026-12-15 | 0.3 | Person's Request Changes: NFR8 paging criteria for every staff list; NFR11 loading, empty and error states; Deferred Test Dependencies table; bundled criteria split into one case each and renumbered; all 39 stories and the SRS-derived criteria kept | Sarah (PO) |
| 2026-12-15 | 0.4 | Review of 0.3 (READY) findings closed: loading, empty and error states on every staff screen; paging for offers and history; AC2.1.8 made testable; AC4.3.6 interim coverage corrected; AC2.1.1, AC6.1.1, AC6.10.1 split | Sarah (PO) |
| 2026-12-15 | 0.5 | Units Generation review R-01: AC1.1.1, AC1.1.2, AC1.4.7 and AC1.5.1 added to Deferred Test Dependencies with interim coverage; no criterion changed | Sarah (PO) |
