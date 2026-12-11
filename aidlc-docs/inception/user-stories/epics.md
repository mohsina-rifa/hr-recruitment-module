# Acme Digital Recruitment System — Epics

BMAD agent: PM (John)

Project: project-2, Recruitment · Expands the six epics approved in the PRD (v0.4, "Epic List"). Scope, order and requirement IDs are unchanged; nothing new is added. User stories and Given/When/Then acceptance criteria are written next, in the AI-DLC User Stories stage.

Sources: `prd.md` (epic list and order rationale), `requirements.md` (FR1–FR8, NFR1–NFR14, NFR9 withdrawn), `brd.md` (BR1–BR22), `srs.md` v1.1 (components and workflows), `personas.md` (P1 job seeker, P2 recruiter, P3 interviewer).

## Epic Overview

| Epic | Title | Personas | Requirements | Business rules | Depends on |
|---|---|---|---|---|---|
| 1 | Foundation, sign-in and job posting | P2, P3 | FR1.1, FR7, FR8, NFR1–NFR2, NFR4–NFR6, NFR10, NFR12–NFR14 | BR14, BR15, BR16 | — |
| 2 | Public job pages that look after themselves | P1, P2 | FR1.2–FR1.7, FR2, NFR8, NFR11 | BR1, BR2 (deadline part), BR3, BR19 | Epic 1 |
| 3 | Apply once with a real CV | P1 | FR3, NFR7 | BR4, BR5, BR12 (snapshot), BR21 | Epics 1–2 |
| 4 | Applicant pipeline and recruiter screen | P2 | FR4.1–FR4.3, FR4.7–FR4.9, NFR7 | BR6, BR7 | Epics 1–3 |
| 5 | Interviews that never clash | P2, P3 | FR5, FR4.4, FR4.11, NFR3 | BR8 (offer part), BR9, BR14, BR15, BR18, BR22 | Epics 1–4 |
| 6 | Offer letters with the right terms | P2 | FR6, FR4.5, FR4.6, FR4.10, FR1.3, NFR7 | BR2, BR8 (hired part), BR10, BR11, BR12 (warning), BR13, BR17, BR20 | Epics 1–5 |

Cross-cutting rules (validation and the one error shape, UTC storage and Dhaka-time judgement, Bangla, access checks with 404 for others' records, audit, logging without personal data, CSRF on every write) start in Epic 1 and apply in every epic. Every epic ends with `make lint` and `make test` passing, coverage at or above the floors (app Python ≥ 80%, browser JS ≥ 65%), and `openapi.yaml` matching the code.

## Epic 1: Foundation, sign-in and job posting

**Goal:** set up the project so it starts and tests with one command, let recruiters and interviewers sign in with role checks, and let recruiters create, edit and publish jobs, with seed data to try it.

**Scope:**
- Repository parts `app/` (Django) and `e2e/` (Playwright), Docker Compose (`db`, `app`), root `Makefile` (`install`, `lint`, `test`, `audit`, `up`), `.env.example`, `.dockerignore`, health endpoint (NFR12, NFR13).
- Shared core: one error body with 422 naming fields and 401/403/404/409, CSRF on every write, UTC/Dhaka time functions, paging, logging without personal data (NFR1, NFR2, NFR5, NFR6, NFR14).
- Sign-in and sign-out for recruiters and interviewers; passwords hashed; role checks on every route (FR7.1–FR7.3).
- Recruiters create, edit and publish jobs: Draft → Published (FR1.1).
- Migrations and idempotent invented seed data, including a Bangla job title (FR8.1, NFR4).
- Committed `openapi.yaml` checked against the code (NFR10).

**Out of this epic:** closing, reopening and the public pages (Epic 2).

**Done when:** a fresh clone runs `make install`, `make test` and `docker compose up`; a seeded recruiter signs in and publishes a job; an interviewer calling a recruiter action gets 403; a signed-out call gets 401.

## Epic 2: Public job pages that look after themselves

**Goal:** give job seekers a searchable, filterable, shareable job list and job pages, with jobs closing at their Dhaka-time deadline or when full, and controlled reopening.

**Scope:**
- Public job list, paged with a stated maximum and a stable sort (FR2.1, NFR8).
- Filters: keyword, department, location, employment type, overlapping salary range, combined with AND; keyword as plain text; Bangla and English, case-insensitive (FR2.2–FR2.4, NFR4).
- Invalid filters answer 422 naming the field; filters, sort and page in the URL (FR2.5, FR2.6).
- Job page; closed or full jobs say so and show no apply button (FR2.7).
- Closing at 00:00 Dhaka on the day after the deadline date (18:00 UTC on D), evaluated on every read and apply (FR1.2, FR1.4).
- Closing when hired equals openings is evaluated here and becomes reachable in Epic 6, when hiring first becomes possible (FR1.3).
- Reopening only with openings remaining and a future deadline; past deadlines refused when publishing or changing a deadline (FR1.5, Q23).
- Changing a published job's terms leaves existing applications unchanged (FR1.6, with the snapshot in Epic 3); closing stops new applications only (FR1.7).
- Phone-readable, keyboard-usable public pages (NFR11).

**Done when:** a job is listed at 23:59:59 Dhaka time on its deadline date and shown as closed at 00:00:00 the next day; a shared search link reproduces the same results.

## Epic 3: Apply once with a real CV

**Goal:** let job seekers apply once per job with a real PDF or DOCX of at most 5 MB, without losing their answers, and snapshot the job's terms.

**Scope:**
- Apply with full name, email and CV only; no phone field; Bangla and English names; length limits (FR3.1, BR21, NFR14).
- One application per person per job: trimmed, case-insensitive email; 409 on a second application, also after Rejected or Withdrawn; safe under simultaneous requests (FR3.2, NFR7).
- CV judged by content (signature, then parsed), 1 byte to 5 MB inclusive, 422 naming `cv` (FR3.3, FR3.4).
- Browser pre-check of type and size; every answer kept when anything fails; server repeats every check (FR3.5).
- Snapshot of the job's salary range and employment type on the application; new applications start at Applied (FR3.6, FR3.7).
- CVs stored privately; refused applications leave no file.

**Done when:** a real PDF and a real DOCX are accepted; a renamed image, an empty file and a 5 MB + 1 byte file are refused with the answers kept; two simultaneous applications with the same email give one 201 and one 409.

## Epic 4: Applicant pipeline and recruiter screen

**Goal:** give the recruiter one screen with every applicant, counts per step and only the allowed moves, every move audited and safe under simultaneous use.

**Scope:**
- Steps Applied → Screening → Interview → Offer → Hired, exits Rejected and Withdrawn (FR4.1).
- Allowed moves: forward one step; back one step with a reason; any active step to Rejected; Withdrawn with a reason (final); undo a rejection to the step it came from with a reason; Hired final (FR4.2).
- Moves that need interviews or offers (Interview → Offer, Offer → Hired) are refused with 409 here and open in Epics 5 and 6.
- Every other move refused with 409 naming the current step and the allowed moves (FR4.3).
- Every move recorded (who, when, from, to, reason), readable, never edited or deleted (FR4.7).
- Simultaneous moves on the same applicant: the stale one answers 409 (FR4.8, NFR7).
- Recruiter screen: every applicant across jobs, paged, filterable by job and step, sortable, counts per step, only allowed moves offered; CV download for recruiters only (FR4.9).

**Done when:** a recruiter moves an applicant Applied → Screening → Interview and back with a reason; a disallowed move answers 409 with the allowed moves; the history shows every move.

## Epic 5: Interviews that never clash

**Goal:** let recruiters schedule, reschedule and cancel interviews with no overlaps and no weekends, give interviewers their "My interviews" view to mark interviews completed, and open the Interview → Offer move once an interview is completed.

**Scope:**
- Schedule for an application at step Interview: one interviewer, start and end entered in Dhaka time, stored in UTC, end after start (FR5.1).
- No overlap for the same interviewer or the same applicant (normalised email across all jobs); half-open times, back-to-back allowed; safe under simultaneous requests (FR5.2, NFR7).
- No interview touching Friday or Saturday, Dhaka time (FR5.3, NFR3).
- States Scheduled → Completed or Cancelled; cancelled interviews free their slot; only recruiters cancel or reschedule; cancellation reason optional (FR5.4, Q26).
- Rescheduling repeats every check, ignoring its own old slot; on failure the old times stay (FR5.5).
- Interviewer's "My interviews": only their own (others 404); Complete with a short note only at or after the end time; no pipeline moves (FR5.6, FR7.3).
- Interview → Offer allowed only after at least one completed interview (FR4.4).
- Leaving step Interview cancels Scheduled interviews, audited (FR4.11).

**Done when:** an overlapping booking for the same interviewer or applicant answers 409; a Friday booking answers 422; an interviewer completes an interview after its end and the recruiter can then move the applicant to Offer.

## Epic 6: Offer letters with the right terms

**Goal:** let recruiters build offers from clauses picked by employment type, warn on changed terms, send and record responses within the opening limit, complete Offer → Hired, and withdraw open offers when applicants are rejected, withdrawn or moved back.

**Scope:**
- Seeded clause catalogue: common, permanent-only and contract-only; no rule engine (FR6.1).
- Offer for an application at step Offer, using the job's current salary and type, with common clauses plus that type's clauses only (FR6.2).
- Explicit warning naming the difference when current terms differ from the application's snapshot (FR6.3).
- States Draft → Sent → Accepted / Declined / Expired / Withdrawn; the recruiter records the response (FR6.4).
- Expiry date in Dhaka time; cannot be sent with a past expiry; Sent offers expire from 00:00 Dhaka the next day; Accepted offers do not expire (FR6.5).
- Sent and Accepted offers reserve an opening; hired plus reserved never exceed openings, safe under simultaneous requests; editing openings can never go below that count (FR6.6, NFR7).
- One open offer per application (FR6.7).
- Printable letter with Bangla and English rendered correctly (FR6.8).
- Offer → Hired only with an Accepted offer, counted once (FR4.5); the job closes when hired equals openings (FR1.3).
- Offer → Interview withdraws the open offer (FR4.6); Rejected or Withdrawn withdraws the open offer and frees its opening, audited (FR4.10).

**Done when:** with one opening, a second offer cannot be sent while the first is Sent or Accepted; hiring the accepted applicant closes the job; rejecting an applicant with a Sent offer frees the opening.

## Order Rationale

Unchanged from the PRD: the moves that need interviews (Interview → Offer) arrive with Epic 5 and the moves that need offers (Offer → Hired, offer withdrawal) with Epic 6, so no epic depends on a later one. Closing a job when hires equal openings (FR1.3) is completed in Epic 6, when hiring first becomes possible. Epics 4 and 6 are the hardest and get the most acceptance criteria and QA checkpoints.

## Coverage Check

Every functional requirement FR1.1–FR8.1 and every active NFR (NFR1–NFR8, NFR10–NFR14; NFR9 withdrawn) appears in at least one epic above, and every business rule BR1–BR22 is mapped in the Epic Overview. No requirement ID was added, removed or renumbered.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-11 | 1.0 | Six approved PRD epics expanded with scope, coverage, dependencies and done conditions; no scope change | John (PM) |
