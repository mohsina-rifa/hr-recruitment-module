# Business Rules — u1-foundation

BMAD agent: Architect (Winston)

The rules this Unit implements, from `stories.md` (US1.1–US1.5), `requirements.md`, `components.md`, `contract-summary.md` and the SRS v1.1.

```yaml
rules:
  - id: BR1.1
    statement: "One command starts the database and the app and runs the migrations."
    category: policy
    applies_to: "the system"
    trigger: "docker compose up on a fresh clone with .env copied from .env.example"
    logic: "IF the stack starts THEN the database is healthy, migrations run, then the app serves the health endpoint (and from u2 the job list page at /)"
    violation: "release check fails"
    source: [FR8.1, NFR12]
  - id: BR1.2
    statement: "The seed is idempotent and never destructive."
    category: policy
    applies_to: "seed command"
    trigger: "every start when SEED_ON_START is true, or make seed"
    logic: "The seed never deletes or updates rows (SRS Database Schema, Notes). Users and clauses: IF a record with the natural key (user email, clause title) exists THEN skip it ELSE create it. Jobs and applications: IF any job already exists THEN skip the whole job and application set, so a recruiter's edit to a seeded job (including its title, AC1.4.8) never makes the seed create a duplicate (AC1.1.3); ELSE create them. Each area's seed is imported inside the command (R-07). u1 seeds one recruiter, two interviewers and published jobs including one with a Bangla title; later Units add theirs"
    violation: "seed test fails"
    source: [FR8.1]
  - id: BR1.3
    statement: "One test command runs every test and writes coverage reports."
    category: policy
    applies_to: "make test"
    trigger: "make test"
    logic: "IF make test runs THEN the app tests (coverage >= 80%), the browser-code tests (coverage >= 65%) and the browser end-to-end tests (report for e2e/) all run, with the tools pinned in the SRS Testing Strategy"
    violation: "make test fails"
    source: [NFR12]
  - id: BR1.4
    statement: "The committed OpenAPI document matches the code."
    category: constraint
    applies_to: "openapi.yaml"
    trigger: "test run"
    logic: "IF the document regenerated from the code differs from the committed openapi.yaml THEN the test fails"
    violation: "contract test fails"
    source: [NFR10]
  - id: BR1.5
    statement: "The health endpoint reports whether the database answers."
    category: policy
    applies_to: "GET /api/v1/health"
    trigger: "call"
    logic: "IF the database answers THEN 200 {status: ok} ELSE 503 with the error body (code unavailable) and no details"
    violation: "—"
    source: [NFR12]
  - id: BR1.6
    statement: "The README explains how to start, test and sign in with invented seed users, with no real secrets."
    category: policy
    applies_to: "README"
    trigger: "release"
    logic: "IF a reader follows the README on a fresh clone THEN they can start, test and sign in"
    violation: "release check fails"
    source: [FR8.1]
  - id: BR2.1
    statement: "Staff sign in with email and password and land on their role's screen."
    category: authorization
    applies_to: "POST /api/v1/auth/login, /login page"
    trigger: "sign-in"
    logic: "IF the email (NFC-normalised, trimmed, lower-cased) and password match an active user THEN start a session; recruiter goes to /recruiter/, interviewer to /my/interviews"
    violation: "401"
    source: [FR7.1]
  - id: BR2.2
    statement: "A failed sign-in never says which part was wrong."
    category: validation
    applies_to: "sign-in"
    trigger: "wrong password or unknown email"
    logic: "IF the email is unknown OR the password is wrong THEN 401 with the same general message"
    violation: "401 not_authenticated"
    source: [FR7.1, NFR5]
  - id: BR2.3
    statement: "Every write needs a CSRF token, including the anonymous sign-in."
    category: authorization
    applies_to: "all writes"
    trigger: "write without a valid token"
    logic: "IF the CSRF token is missing or wrong THEN 403 csrf_failed and no session is created"
    violation: "403"
    source: [NFR5]
  - id: BR2.4
    statement: "Sign-out ends the session."
    category: authorization
    applies_to: "POST /api/v1/auth/logout"
    trigger: "sign-out"
    logic: "IF a signed-in user signs out THEN 204 and any later staff call answers 401"
    violation: "—"
    source: [FR7.1]
  - id: BR2.5
    statement: "Logs never hold passwords, emails or names."
    category: policy
    applies_to: "logging"
    trigger: "any request"
    logic: "IF a log line is written THEN it holds ids and codes only"
    violation: "log test fails"
    source: [NFR6]
  - id: BR2.6
    statement: "Passwords are stored only as a slow adaptive hash."
    category: constraint
    applies_to: "User.password"
    trigger: "user created or password set"
    logic: "IF a password is set THEN only a slow adaptive hash (the SRS-pinned default hasher) is stored"
    violation: "—"
    source: [NFR5]
  - id: BR3.1
    statement: "Staff API calls without a session answer 401."
    category: authorization
    applies_to: "every staff endpoint"
    trigger: "call with no session"
    logic: "IF no one is signed in THEN 401 not_authenticated in the error body"
    violation: "401"
    source: [FR7.2, NFR1]
  - id: BR3.2
    statement: "Staff pages send signed-out visitors to sign in."
    category: authorization
    applies_to: "/recruiter/ and /my/ pages"
    trigger: "page request with no session"
    logic: "IF no one is signed in THEN redirect to /login"
    violation: "redirect"
    source: [FR7.2]
  - id: BR3.3
    statement: "The wrong role answers 403."
    category: authorization
    applies_to: "recruiter-only and interviewer-only endpoints"
    trigger: "call by the other role"
    logic: "IF the caller's role does not match the endpoint's role THEN 403 forbidden and nothing changes"
    violation: "403"
    source: [FR7.2, FR7.3]
  - id: BR3.4
    statement: "Unexpected errors answer a generic 500."
    category: policy
    applies_to: "every endpoint"
    trigger: "unhandled error"
    logic: "IF an unexpected error happens THEN 500 server_error with a generic message and a request id; the error is logged; no stack trace is returned"
    violation: "500"
    source: [NFR1]
  - id: BR4.1
    statement: "A recruiter creates a job as a Draft."
    category: policy
    applies_to: "POST /api/v1/jobs"
    trigger: "create"
    logic: "IF all fields are valid THEN save with status draft and answer 201"
    violation: "422"
    source: [FR1.1]
  - id: BR4.2
    statement: "Job fields are validated on create and edit."
    category: validation
    applies_to: "Job"
    trigger: "create or edit"
    logic: "IF a required field is missing or empty, openings < 1, salary_min or salary_max < 0 or not a whole number, salary_min > salary_max, employment_type not permanent or contract, title > 150, description > 10000, department > 100 or location > 100 characters THEN 422 validation_error naming each failing field; lengths count characters, so Bangla text up to the limit is kept unchanged"
    violation: "422"
    source: [FR1.1, NFR1, NFR14]
  - id: BR4.3
    statement: "Draft jobs are never public."
    category: authorization
    applies_to: "public job query"
    trigger: "public list, search or job page"
    logic: "IF a job is draft THEN it is not listed and its page answers 404"
    violation: "404"
    source: [FR1.1, FR2.7]
  - id: BR4.4
    statement: "A recruiter edits a job's fields."
    category: policy
    applies_to: "PATCH /api/v1/jobs/{id}"
    trigger: "edit"
    logic: "IF the edit is valid THEN save and answer 200 with the job"
    violation: "422"
    source: [FR1.1, FR1.6]
  - id: BR4.5
    statement: "Staff lists are paged."
    category: validation
    applies_to: "GET /api/v1/jobs and every staff list"
    trigger: "list"
    logic: "IF page_size is absent THEN 20; IF page_size > 100 or page is invalid THEN 422 naming the field; answer count, page, page_size and results"
    violation: "422"
    source: [NFR8]
  - id: BR4.6
    statement: "The jobs panel shows an empty state."
    category: policy
    applies_to: "recruiter jobs panel"
    trigger: "no jobs"
    logic: "IF no jobs exist THEN show a no-jobs-yet message with the create action"
    violation: "—"
    source: [NFR11]
  - id: BR4.7
    statement: "Openings can never fall below hired plus reserved."
    category: constraint
    applies_to: "openings edit"
    trigger: "PATCH openings"
    logic: "IF the new openings < hired_count(job_id) + reserved_count(job_id, now), read under the job row lock, THEN 422 naming openings; in u1 both counts are 0"
    violation: "422"
    source: [FR1.6, FR6.6]
  - id: BR5.1
    statement: "A job can be published only with a deadline of today or later in Dhaka."
    category: validation
    applies_to: "POST /api/v1/jobs/{id}/publish"
    trigger: "publish"
    logic: "IF deadline < dhaka_date(now) THEN 422 naming deadline and the job stays draft ELSE status published, published_at = now"
    violation: "422"
    source: [FR1.1]
  - id: BR5.2
    statement: "A Published job's deadline cannot be moved into the past."
    category: validation
    applies_to: "PATCH deadline on a published job"
    trigger: "edit"
    logic: "IF the job is published AND the new deadline < dhaka_date(now) THEN 422 naming deadline and the old deadline stays"
    violation: "422"
    source: [FR1.1]
  - id: BR5.3
    statement: "Only a Draft can be published."
    category: constraint
    applies_to: "publish"
    trigger: "publish"
    logic: "IF status is not draft THEN 409 conflict and nothing changes"
    violation: "409"
    source: [FR1.1]
  - id: BR5.4
    statement: "Publishing writes an audit entry."
    category: policy
    applies_to: "publish"
    trigger: "successful publish"
    logic: "IF a job is published THEN record(actor, job.published, job, {status}) in the same transaction"
    violation: "—"
    source: [FR4.6]
  - id: BR6.1
    statement: "One clock and one set of time helpers."
    category: policy
    applies_to: "all time-dependent rules"
    trigger: "any rule that depends on time"
    logic: "IF a rule depends on time THEN it takes now as an argument; only now_utc() in core/time.py reads the clock; dhaka_date and deadline_cutoff_utc exist only in core/time.py"
    violation: "—"
    source: [FR1.2]
  - id: BR6.2
    statement: "Opening counts start at zero."
    category: calculation
    applies_to: "hired_count, reserved_count"
    trigger: "u1"
    logic: "IF called in u1 THEN hired_count(job_id) in the Applications area's selectors = 0 and reserved_count(job_id, now) in the Offers area's selectors = 0; each carries a comment naming the Unit that replaces it (u4 for hired_count, u6 for reserved_count); a unit test checks that both return 0 and that Jobs calls them for the openings floor (the is-open rule that also uses hired_count is built in u2-public-jobs)"
    violation: "—"
    source: [FR6.6]
  - id: BR6.3
    statement: "No circular imports."
    category: constraint
    applies_to: "all modules, including the seed command"
    trigger: "test run"
    logic: "IF any area module is imported on its own THEN it loads without importing a module that imports it back"
    violation: "import-cycle test fails"
    source: [NFR13]
```

## Summary

| Group | Rules | Covers |
|---|---|---|
| Setup | BR1.1–BR1.6 | Start, seed, test command, OpenAPI, health, README |
| Sign-in | BR2.1–BR2.6 | Sign-in, uniform 401, CSRF, sign-out, logs, hashing |
| Access | BR3.1–BR3.4 | 401, redirect, 403, generic 500 |
| Jobs | BR4.1–BR4.7 | Draft, validation, not public, edit, paging, empty state, openings floor |
| Publish | BR5.1–BR5.4 | Deadline, no past deadline, Draft only, audit |
| Shared | BR6.1–BR6.3 | One clock, zero counts, no import cycles |
