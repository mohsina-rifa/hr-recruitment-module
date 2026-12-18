# Acme Digital Recruitment System Product Requirements Document (PRD)

BMAD agent: PM (John)

Project: project-2, Recruitment · Inputs: `requirements.md` (approved), `brd.md` (approved)

## Goals and Background Context

### Goals

- Job posts close themselves at their Dhaka-time deadline or when every opening is filled, so no late application is ever accepted.
- Job seekers find jobs quickly on a phone, in Bangla or English, and share a search by its URL.
- Each person applies once per job with a real PDF or DOCX CV of at most 5 MB, without losing their answers when something fails.
- Every applicant moves only through allowed steps, and every move shows who made it and when.
- Interviews never clash for an interviewer or an applicant, and never fall on Friday or Saturday.
- Offer letters carry only the clauses for the job's employment type, and offers never exceed openings.
- The recruiter sees every applicant and the count at each step on one screen.

### Background Context

Acme Digital's last backend engineer hiring round failed at each step: the post stayed open two months past its 15 March deadline, the recruiter received 200 CVs including fake PDFs, an empty file and seven duplicate applicants, one candidate was hired without any interview, an interviewer was double-booked, and four offers went out for two openings — one contract hire receiving permanent-employee terms.

This product replaces that manual, error-prone process with a system that enforces the order of recruitment: public job pages that look after themselves, a single recruiter screen, clash-free interviews and rule-based offer letters. Candidates stay public users without accounts; only recruiters and interviewers sign in. Requisition approval, email, candidate accounts, scorecard templates and a Kanban board are out of scope.

### Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-11 | 0.1 | First draft from the approved requirements and BRD | John (PM) |
| 2026-12-11 | 0.2 | Self-consistency check: five summaries completed (FR1, FR3, FR4, FR6, NFR3), no scope change | John (PM) |
| 2026-12-11 | 0.3 | UI goals (interviewer view, one recruiter screen, assignment accessibility rules), technical assumptions, epic list, checklist results, next steps | John (PM) |
| 2026-12-11 | 0.4 | Repository structure, service architecture, testing requirements and Architect prompt synced to the approved Django architecture | John (PM) |

## Requirements

The PRD keeps the approved requirement IDs from `requirements.md` so traceability stays intact. Each line below summarises the requirement; the full wording and Given/When/Then acceptance criteria live in `requirements.md`.

### Functional

- **FR1 Job posts close themselves.** Recruiters create, edit and publish jobs (Draft → Published → Closed) with title, description, department, location, employment type (permanent or contract), salary range in BDT, openings and a deadline date. A job stops taking applications at 00:00 Dhaka time on the day after its deadline (18:00 UTC on the deadline date), or as soon as hires equal openings; closing is checked on every request, so no background job is needed. Past deadlines are refused at publish or deadline change. A closed job stops new applications only; existing applicants carry on. Reopening needs openings left and a future deadline. (FR1.1–FR1.7)
- **FR2 Public job search.** A paged, sorted list of open jobs, filtered by keyword, department, location, type and salary range overlap; keyword input is plain text (`' OR 1=1 --` is literal); Bangla and English search; filters kept in the URL; invalid filters answer 422; closed or full jobs say so and show no apply button. (FR2.1–FR2.7)
- **FR3 Apply once with a real CV.** Full name, email and CV only; one application per person per job (email compared case-insensitively, including after Rejected or Withdrawn); CV must truly be PDF or DOCX by content and 1 byte to 5 MB; checked in the browser first and always on the server; answers kept on failure; each application snapshots the job's salary and type and starts at Applied. (FR3.1–FR3.7)
- **FR4 Applicant pipeline.** Applied → Screening → Interview → Offer → Hired, exits Rejected and Withdrawn. Recruiters move forward one step, back one step with a reason, undo a rejection with a reason, back to the step it was rejected from; Hired and Withdrawn are final; Offer needs a completed interview, Hired needs an accepted offer. Rejecting, withdrawing or moving back from Offer withdraws the open offer and frees its opening once; leaving Interview cancels scheduled interviews. Every move is audited; simultaneous moves are safe. The recruiter screen shows every applicant, counts per step and only allowed moves. (FR4.1–FR4.11)
- **FR5 Interviews never clash.** Recruiters schedule, reschedule and cancel (reason optional); no overlap for the same interviewer or applicant (back-to-back allowed); nothing touching Friday or Saturday in Dhaka time; rescheduling repeats every check; interviewers see only their own interviews and mark them completed with a note, never before the scheduled end. (FR5.1–FR5.6)
- **FR6 Offer letters from clauses.** A minimal seeded clause catalogue (common, permanent-only, contract-only) chosen by employment type only; offers use current job terms and warn when they differ from the application snapshot; offer states Draft → Sent → Accepted / Declined / Expired / Withdrawn, recorded by the recruiter; expiry date not in the past when sent; Sent offers expire after their expiry date, Accepted offers do not; Sent and Accepted offers plus hires never exceed openings, an Accepted offer whose applicant becomes Hired counted once, also under simultaneous requests; one open offer per application; letters print correctly in Bangla and English. (FR6.1–FR6.8)
- **FR7 Sign-in and access.** Recruiters and interviewers sign in with hashed passwords; every route checked on the server (401 / 403); records outside a user's own answer 404. (FR7.1–FR7.3)
- **FR8 Ready to try.** Migrations and invented seed data: a recruiter, two interviewers, the clause catalogue, open and closed jobs (one with a Bangla title) and applications at several steps. (FR8.1)

### Non Functional

- **NFR1** Server-side validation everywhere; errors are 422 naming the fields, or 401, 403, 404, 409, with one JSON error shape; never a crash or stack trace.
- **NFR2** Instants stored in UTC, dates and deadlines judged in Dhaka time (UTC+6), times shown in Dhaka time.
- **NFR3** Working days are Sunday to Thursday; applied to interviews through FR5.3. Deadlines and offer expiry are calendar dates, not moved by weekends.
- **NFR4** Bangla and English work from saving to printing (UTF-8, Unicode-normalised comparison).
- **NFR5** Hashed passwords, parameterised queries, escaped output, uploads stored outside the web root and never executed, per-object authorisation, no secrets in the repository.
- **NFR6** Logs hold no passwords, tokens, CV contents or personal data.
- **NFR7** Duplicates, clashes, offer limits and pipeline moves stay correct under simultaneous requests.
- **NFR8** Every growing list is paged with a stated maximum page size.
- **NFR9** Withdrawn: no performance benchmark is set.
- **NFR10** A committed OpenAPI document matches every endpoint.
- **NFR11** Public pages work on a phone (360 px and up); loading, empty and error states shown; keyboard usable; real labels; status not shown by colour alone.
- **NFR12** One command starts the system and one runs all tests with coverage per part (API ≥ 80%, web ≥ 65%).
- **NFR13** Zero linter errors with no rule switched off; function complexity ≤ 15; under 5% duplication; no dependency with a known high or critical vulnerability.
- **NFR14** Server-checked length limits per field, counted in Unicode characters.

## User Interface Design Goals

### Overall UX Vision

Plain, fast and trustworthy. Job seekers see clear job pages that never mislead them about whether a job is open, and an apply form that never loses their answers. The recruiter works from one screen that shows the whole pipeline at a glance and offers only the moves the rules allow, so mistakes are prevented rather than corrected.

### Key Interaction Paradigms

- Filters, sort and page live in the URL: every search can be shared, bookmarked and reloaded.
- Closed or full jobs say so at the top of the page and show no apply button.
- Forms validate in the browser before submit (CV type and size before upload) and show the server's field errors next to the fields, keeping every answer.
- The recruiter screen shows the count of applicants per step and, for each applicant, only the allowed moves; moves that need a reason ask for it; destructive actions (reject, withdraw, cancel interview) ask for confirmation naming the applicant.
- Every list shows distinct loading, empty and error states; never a blank page.
- Dates and times are shown in Dhaka time.

### Core Screens and Views

Public (no sign-in):
- Job list with search and filters
- Job detail page with apply form

Recruiter (sign-in) — the one recruiter screen, with panels or views inside it:
- Applicant pipeline: every applicant across jobs, filter by job and step, counts per step, allowed moves, move history
- Job management: create, edit, publish, reopen
- Interview scheduling for an applicant: schedule, reschedule, cancel
- Offer builder for an applicant: clauses by employment type, snapshot-difference warning, send, record response, printable letter

Shared:
- Sign-in page for recruiters and interviewers

Interviewer (sign-in):
- A minimal "My interviews" list: their own interviews only, with "mark completed" and a short note (FR5.6). Approved by the person: the brief names one recruiter screen, and interviewers need this minimal view to carry out FR5.6.

The recruiter's "one screen" is one place with panels for pipeline, jobs, interviews and offers (approved by the person).

### Accessibility: Custom Requirements

The assignment's accessibility rules, with no separate formal WCAG compliance target: every function usable with the keyboard, real labels on every field, status never shown by colour alone, pages readable on a phone (NFR11).

### Branding

No brand guide was provided. Use the name "Acme Digital", one consistent, plain style across all pages, real labels, no filler text, no random gradients and no emoji used as icons. Bangla text must render with a font that supports it.

### Target Device and Platforms: Web Responsive


Public pages work on phones from 360 px wide and on desktop. The recruiter screen targets desktop and tablet first, but stays usable on a phone.

## Technical Assumptions

The tech stack (languages, frameworks, database) is not chosen here: it is decided by the Architect at the architecture stage and recorded with its reasons in the SRS. These assumptions are constraints the Architect must meet.

### Repository Structure: Monorepo

One public GitHub repository holds two parts, as the assignment's submission format expects: `app/`, one Django application that serves both the REST API and the web pages, and `e2e/`, the Playwright browser UI tests. A root `Makefile` gives `make install` and `make test`. The BMAD framework (`_bmad/`) and the committed AI-DLC records (`aidlc-docs/`) live in the same repository; the AI-DLC working folder `aidlc/` stays local and Git-ignored.

### Service Architecture

A monolith: one Django application with one PostgreSQL database. The application serves the REST API (Django REST Framework, under `/api/`, through which every write passes) and renders the public job pages, the recruiter screen and the interviewer view with Django Templates, with Alpine.js for small interactions. There is no separate front-end app or SPA. No microservices or serverless functions: the system is small, runs locally, and the concurrency rules (duplicates, clashes, offer limits) are simplest to enforce inside one database transaction. Stack approved by the Architect, see the SRS Tech Stack.

### Testing Requirements

Full testing pyramid, as the team practices require:
- **Acceptance scenario tests first:** every acceptance criterion and edge case is written as a runnable test named after it before the code (team practice, Methodology: custom).
- **Unit tests** for every business rule, away from the database and the network (deadline boundary, pipeline moves, clash detection, weekend check, offer limit, clause selection, email comparison, file signature).
- **API tests** call every endpoint once with good input and once with bad, checking status code and body (201/200, 422 naming fields, 401, 403, 404, 409).
- **Concurrency tests** for duplicate applications, interview clashes, offer limits and simultaneous pipeline moves.
- **Browser UI tests** for the main flows in their own folder, whose config starts the app.
- One command (`make test`) runs every test and writes the reports: Python coverage for the app (API, pages and templates) ≥ 80%; JavaScript coverage for the Alpine.js code (Vitest) ≥ 65%, which is the "web" figure; and a Playwright test report for `e2e/`.
- Test data includes Bangla names and text.

### Additional Technical Assumptions and Requests

- The database must enforce rules under concurrency: unique constraints (one application per job and lower-cased email), transactions with row locking or equivalent for offer limits and pipeline moves, and a way to prevent overlapping interview intervals.
- Schema created by migrations; invented seed data loaded so the app can be tried at once.
- All instants stored in UTC; the company time zone (Asia/Dhaka, UTC+6) is a setting used for every date judgement and display.
- CV files are checked by content signature (PDF, DOCX), stored on local disk outside the web root under generated names, and never executed or parsed.
- The API is described by a committed OpenAPI file (`openapi`, `swagger` or `api-docs`, `.yaml`/`.yml`/`.json`, at most four folders deep).
- Settings come from environment variables; `.env.example` lists every one; `.env` is never committed.
- Start with one command (`docker compose up`, with a `.dockerignore` beside each Dockerfile, or the stack's usual commands in the README); local run only, no hosted environment or hosted CI.
- No email service, no candidate accounts, no external integrations.
- Text search must handle Bangla and English with Unicode normalisation and case-insensitive matching; no external search engine is assumed.
- The stack must be one of the assignment's permitted names (for example node, python, php, java, go, dotnet for the back end; react, vue, angular or static for the web; playwright or cypress for UI tests).
- Dependencies have no known high or critical vulnerabilities, and lock files are committed.

## Epic List

Each epic delivers working, testable functionality on top of the ones before it. Cross-cutting rules (validation and error shape, UTC/Dhaka time, Bangla, access checks, audit, logging without personal data) start in Epic 1 and apply in every epic. The full epic descriptions, user stories and Given/When/Then acceptance criteria are written in the AI-DLC User Stories stage as their own documents; this list sets their order and goals. The applicant pipeline (Epic 4) and offer letters (Epic 6) are the two hardest epics and get the most acceptance criteria and QA checkpoints.

- **Epic 1: Foundation, sign-in and job posting** — Set up the project to start and test with one command, let recruiters and interviewers sign in with role checks, and let recruiters create, edit and publish jobs, with seed data to try it. (FR1.1, FR7, FR8, NFR1–NFR2, NFR4–NFR6, NFR10, NFR12–NFR14)
- **Epic 2: Public job pages that look after themselves** — Give job seekers a searchable, filterable, shareable job list and job pages, with jobs closing at their Dhaka-time deadline or when full, and controlled reopening. (FR1.2–FR1.7, FR2, NFR8, NFR11)
- **Epic 3: Apply once with a real CV** — Let job seekers apply once per job with a real PDF or DOCX of at most 5 MB, without losing their answers, and snapshot the job's terms. (FR3, NFR7)
- **Epic 4: Applicant pipeline and recruiter screen** — Give the recruiter one screen with every applicant, counts per step and only allowed moves (Applied → Screening → Interview, back moves, Rejected, Withdrawn, undo rejection), every move audited and safe under simultaneous use. (FR4.1–FR4.3, FR4.7–FR4.9, NFR7)
- **Epic 5: Interviews that never clash** — Let recruiters schedule, reschedule and cancel interviews with no overlaps and no weekends, give interviewers their "My interviews" view to mark interviews completed, and open the Interview → Offer move once an interview is completed. (FR5, FR4.4, FR4.11, NFR3)
- **Epic 6: Offer letters with the right terms** — Let recruiters build offers from clauses picked by employment type, warn on changed terms, send and record responses within the opening limit, complete Offer → Hired, and withdraw open offers when applicants are rejected, withdrawn or moved back. (FR6, FR4.5, FR4.6, FR4.10, FR1.3, NFR7)

Order rationale: the pipeline moves that need interviews (Interview → Offer) arrive with Epic 5, and the moves that need offers (Offer → Hired, offer withdrawal) arrive with Epic 6, so no epic depends on a later one. Closing a job when hires equal openings (FR1.3) is completed in Epic 6, when hiring first becomes possible.

## Checklist Results Report

PM checklist (BMAD `pm-checklist`) run on this PRD with `requirements.md` and `brd.md` as its companions. Items about stories are marked deferred: stories and their acceptance criteria are produced in the AI-DLC User Stories stage.

| Category | Status | Notes |
|---|---|---|
| 1. Problem Definition & Context | PASS | Problem, affected users, impact and objectives in the BRD; competitive and market analysis not applicable (internal tool); personas deferred to User Stories; no timeframe set |
| 2. MVP Scope Definition | PARTIAL | Scope, out-of-scope and rationale clear; no future-enhancements section or post-MVP learning goals (not asked by the brief) |
| 3. User Experience Requirements | PASS | Flows, edge cases, error handling, accessibility, platforms and core screens covered; no user-perceived performance target (NFR9 withdrawn by decision) |
| 4. Functional Requirements | PASS | Every FR testable, IDs stable, WHAT not HOW; story items deferred |
| 5. Non-Functional Requirements | PARTIAL | Security, privacy, errors and concurrency specified; performance, throughput, scalability, availability and backup deliberately not set (no approved target, local run only) |
| 6. Epic & Story Structure | PASS (stories deferred) | Six sequential epics with goals and FR mapping; Epic 1 includes setup and one-command test; story breakdown in the User Stories stage |
| 7. Technical Guidance | PASS | Monolith and monorepo with trade-offs; concurrency enforcement flagged for an architectural deep-dive; stack decision handed to the Architect |
| 8. Cross-Functional Requirements | PARTIAL | API (REST + OpenAPI), migrations and seed defined; data entities and ERD come at architecture; CV and applicant data retention not defined |
| 9. Clarity & Communication | PASS | Consistent terms, versioned change log, process diagram in the BRD, approvals recorded |

**Overall:** about 85% complete. **Readiness: ready for the Architect.**

**Critical deficiencies:** none.

**Recommendations (no new scope):**
- Architect: choose how the database prevents overlapping interviews and over-committed offers under simultaneous requests, and record the choice and its reasons in the SRS.
- Architect: define the data entities, relationships and ERD from FR1–FR8.
- Open for the person: how long CVs and applicant data are kept is not defined; the brief does not ask for it, so it stays out of scope unless the person decides otherwise.

## Next Steps

### UX Expert Prompt

Using this PRD (`aidlc-docs/inception/requirements/prd.md`), `requirements.md` and `brd.md`, write the personas (recruiter, interviewer, job seeker) and the front-end spec for the public job list and job page, the one recruiter screen with its panels, the interviewer's "My interviews" view and the sign-in page, keeping filters in the URL, phone-ready public pages, keyboard use, Bangla text and Dhaka-time display.

### Architect Prompt

Using this PRD, `requirements.md` and `brd.md`, choose the stack from the assignment's permitted names and design one Django monolith (DRF REST API plus Django Templates pages with Alpine.js) with one PostgreSQL database in a monorepo of `app/` and `e2e/`. Write the SRS with every "You decide" choice and approved decision (Q1–Q26) and its reason, the architecture diagram and the ERD; show how duplicates, interview clashes, offer limits and pipeline moves stay correct under simultaneous requests; store times in UTC and judge dates in Dhaka time; and define the OpenAPI file.
