# Units of Work

BMAD agent: Architect (Winston)

Derived from the approved Domain Design (`components.md`, `decisions.md`), `requirements.md` (FR1–FR8, NFRs) and `stories.md` (six epics, 39 stories). The plan was approved by the person on 2026-12-15 (`units-generation-questions.md`): one Unit per approved epic, all in one Django monolith.

## Unit Table

| Unit ID | Directory | Epic | Kind | Deployment | Complexity | Stories |
|---|---|---|---|---|---|---|
| U1 | u1-foundation | Epic 1: Foundation, sign-in and job posting | service | shared (one Django monolith) | L | US1.1–US1.5 |
| U2 | u2-public-jobs | Epic 2: Public job pages that look after themselves | service | shared | M | US2.1–US2.5 |
| U3 | u3-apply | Epic 3: Apply once with a real CV | service | shared | M | US3.1–US3.4 |
| U4 | u4-pipeline-screen | Epic 4: Applicant pipeline and recruiter screen | service | shared | XL | US4.1–US4.9 |
| U5 | u5-interviews | Epic 5: Interviews that never clash | service | shared | L | US5.1–US5.6 |
| U6 | u6-offers | Epic 6: Offer letters with the right terms | service | shared | XL | US6.1–US6.10 |

Every Unit is `service`: it adds models, migrations, services, API endpoints, pages and tests to the one deployable started by `docker compose up`. No Unit is a separate deployable, spec, library or packaging artefact.

## Unit Definitions

### U1 — u1-foundation

- **Description:** The runnable project, staff sign-in, role checks and draft and published jobs.
- **Components touched:** Core, Accounts, Audit, Jobs (lifecycle part).
- **Responsibilities:**
  - Project skeleton: Django settings from environment variables, PostgreSQL with `btree_gist`, Docker Compose, Dockerfile with `.dockerignore`, `.env.example`, Makefile with `make install` and `make test`, README, OpenAPI document (drf-spectacular), linters, test configuration with coverage for API, web and `e2e/`.
  - Core: `now_utc()`, Dhaka date functions and the deadline cutoff, the one error body, paging, health endpoint.
  - Seed command (R-07): idempotent, loading data through each area's own services; every cross-area import sits inside the command function, and the seed command is included in the test that imports every area module on its own. U1 seeds users and jobs; later Units add their own seed data the same way.
  - Accounts: users, roles, sign-in and sign-out, CSRF on login, 401/403/404 rules.
  - Audit: append-only `AuditEntry` and `record()`.
  - Jobs: create and edit drafts, publish with the Dhaka-date check, job row lock helper.
  - The import-cycle test required by ADR-002.
  - Temporary opening counts (R-02): U1 creates `hired_count(job_id)` in the Applications area's `selectors` and `reserved_count(job_id, now)` in the Offers area's `selectors`, each returning 0, so the opening-limit rule runs in the real app from U1 onward (the is-open rule that also uses them is built in U2). A unit test checks that both return 0 and that Jobs calls them for the openings floor. Each carries a comment naming the Unit that replaces it.
- **Boundaries:** No public job pages, no applications. Four U1 criteria need later Units and are deferred (Deferred Test Dependencies in `stories.md`, QA checkpoint QC1):

  | Criterion | Completed in | Covered meanwhile by |
  |---|---|---|
  | AC1.1.1 | U2 (US2.1) | Release check that the app and database start, migrations run and the health endpoint answers |
  | AC1.1.2 | U6 (US6.1) | Seed test for the recruiter, two interviewers and published jobs including one with a Bangla title, and that a second run changes nothing |
  | AC1.4.7 | U2 (US2.3) | Unit test that the public-visible job query excludes Draft jobs |
  | AC1.5.1 | U2 (US2.1) | API test that publishing sets Published and the published time; unit test that the public-visible job query includes it |
- **Implementation notes:** Proves the run setup and the one test command (team.md, Walking Skeleton).

### U2 — u2-public-jobs

- **Description:** Public job list, search, filters, job page, deadline closing and reopening.
- **Components touched:** Jobs (public part, is-open rule, reopen), Core (paging).
- **Responsibilities:** Public list and job page templates; keyword search (Bangla and English, case-insensitive), department, location, type and overlapping salary filters in the URL; the is-open rule evaluated on every read (deadline at 18:00 UTC on D); close and reopen with audit entries.
- **Closes from earlier Units:** named tests for AC1.1.1 and AC1.5.1 (US2.1) and AC1.4.7 (US2.3).
- **Carried from U1 review (2026-12-17):** builds `job_is_open(job, now, hired)` (removed from U1 as unused) and NFC-normalised comparison for keyword search (NFR4.1, NFR14.1); extends U1's `public_jobs(now)`.
- **Seed:** adds closed jobs through the Jobs services.
- **Boundaries:** AC2.4.5 is completed in U4, and AC2.3.5 and AC2.5.3 in U6; unit tests with injected counts cover them meanwhile. The opening counts are still the U1 zero versions.

### U3 — u3-apply

- **Description:** Applying to an open job with a real CV, once per job.
- **Components touched:** Applications (apply part).
- **Responsibilities:** Application form and API with CSRF; normalised email key and unique (job, email_key); PDF and DOCX content validation with pypdf and python-docx, 1 byte to 5 MB; private CV storage with cleanup on failed transactions; salary and type snapshot; keeping the form's answers on errors.
- **Seed:** adds applications at step Applied through the Applications services.
- **Boundaries:** AC3.2.2 and AC3.2.3 are completed in U4; database uniqueness tests cover them meanwhile. The opening counts are still the U1 zero versions.

### U4 — u4-pipeline-screen

- **Description:** The applicant pipeline and the recruiter screen.
- **Components touched:** Applications (pipeline part), RecruiterScreen, Jobs (`hired_count` selector use).
- **Responsibilities:** `allowed_moves`, forward, back with reason, reject and undo, withdraw; applicant `version` with 409 on stale moves; deadlock or lock timeout as 409 `try_again`; immutable `PipelineEvent` history; CV download for recruiters; the recruiter screen with the applicants and jobs panels, filters in the URL, paging, loading, empty and error states; `hired_count` selector.
- **Replaces the zero count:** `hired_count(job_id)` now counts Hired applications for the job. Tested here by an integration test that sets applications to Hired directly and checks the count and the is-open rule; the named tests through real hiring follow in U6.
- **Closes from earlier Units:** named tests for AC2.4.5 (US4.2), AC3.2.2 (US4.4) and AC3.2.3 (US4.5).
- **Seed:** moves seeded applications to several steps through the pipeline services.
- **Boundaries:** AC4.3.6, AC4.4.2 and AC4.6.5 are completed in U5, and AC4.6.6 in U6.

### U5 — u5-interviews

- **Description:** Clash-free scheduling and interviewer completion.
- **Components touched:** Interviews, Applications (cancel on leaving Interview, has-completed-interview), RecruiterScreen (interviews panel).
- **Responsibilities:** Schedule, reschedule and cancel; Dhaka input stored in UTC; exclusion constraints per interviewer and per normalised applicant email; Friday and Saturday refusal; interviewer's own list and completion; interviews panel; enabling Interview → Offer.
- **Closes from earlier Units:** named tests for AC4.3.6 (US5.1), AC4.4.2 and AC4.6.5 (US5.6).
- **Seed:** adds scheduled and completed interviews through the Interviews services.

### U6 — u6-offers

- **Description:** Offer letters within the opening limit, and hiring.
- **Components touched:** Offers, Applications (withdraw open offer, Offer → Hired), Jobs (row lock, `reserved_count` selector use), RecruiterScreen (offers panel).
- **Responsibilities:** Clause catalogue and copying into offers; snapshot-difference warning; Draft → Sent → Accepted / Declined / Expired / Withdrawn; expiry at 00:00 Dhaka; opening limit under the job row lock in lock order job → application → offer; one open offer per application; printable Bangla and English letter; hire; automatic withdrawal; offers panel.
- **Replaces the zero count:** `reserved_count(job_id, now)` now follows the SRS v1.1 reservation rule: Sent offers not past their cutoff (00:00 Dhaka after the expiry date, excluded even before they are marked `expired`) plus Accepted offers whose applicant is not yet Hired; Draft, Declined, Expired and Withdrawn offers reserve nothing, and a Hired applicant counts once, in `hired_count`, never also as reserved. Tested by the opening-limit criteria of US6.6 including the concurrency tests, and by unit tests of the pure reservation rule for an offer at its cutoff and a Hired applicant with an Accepted offer.
- **Closes from earlier Units:** named tests for AC1.1.2 (US6.1, full seed), AC2.3.5 and AC2.5.3 (US6.9, real hired count) and AC4.6.6 (US6.9).
- **Seed:** adds the clause catalogue and offers through the Offers services, completing AC1.1.2.
- **Zero-count check:** after U6 no zero-count version remains; a test asserts both counts reflect real data.

## Constraints for every Unit

- Acceptance scenarios are written before the code and unit tests after it (team.md Testing Posture); every acceptance criterion and edge case has a test named after it.
- Cross-area imports stay inside functions and model references use lazy strings (ADR-002).
- Coverage floors: API ≥ 80%, web ≥ 65%. Lint clean, complexity ≤ 15, duplication < 5%.
