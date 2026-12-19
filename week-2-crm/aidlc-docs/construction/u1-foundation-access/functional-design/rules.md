# Business Rules: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (FR5, FR6, NFR2 to NFR4, NFR10, NFR11, A1, A4), `stories.md` (US1.1 to US1.6), `contract-summary.md` (sections 2, 5, 6).

## Source of truth

```yaml
rules:
  - id: BR1.1
    statement: A user signs in with email and password and is signed in with exactly one role.
    category: authorization
    applies_to: AppUser
    trigger: Login request
    logic: IF email and password match a stored user THEN start a session with that user's role; ELSE refuse.
    violation_behaviour: 401 Unauthorized; the user stays signed out.
    source: A1; AC1.2.1, AC1.2.2
  - id: BR1.2
    statement: Passwords are stored only as one-way hashes.
    category: constraint
    applies_to: AppUser.password_hash
    trigger: Create user or change password
    logic: IF a password is set THEN store its hash; a plain password is never written to the database.
    violation_behaviour: The save is refused; no plain password reaches storage.
    source: NFR2; AC1.2.4
  - id: BR1.3
    statement: Every protected route needs a signed-in user.
    category: authorization
    applies_to: All routes except login
    trigger: Any request to a protected route
    logic: IF no valid session or credential THEN refuse.
    violation_behaviour: 401 Unauthorized.
    source: NFR2; AC1.2.3
  - id: BR1.4
    statement: A failed request is answered with the first failing check, in this order: sign-in (401), role (403), ownership (404).
    category: policy
    applies_to: All protected routes
    trigger: Any protected request
    logic: CHECK sign-in; IF it passes CHECK role; IF it passes CHECK ownership.
    violation_behaviour: The first failing check sets the status; later checks are not run.
    source: NFR2; contract-summary.md section 2
  - id: BR1.5
    statement: The role and ownership are checked on the server for every route; the screen never decides access.
    category: authorization
    applies_to: All routes
    trigger: Any request
    logic: IF the caller's role is not allowed for the action THEN refuse with 403; IF the record is not the caller's and the caller is a Salesperson THEN refuse with 404.
    violation_behaviour: 403 for a wrong role; 404 for another user's record.
    source: NFR2; FR5.1; FR5.2; AC1.3.1 to AC1.3.5
  - id: BR1.6
    statement: Every input is checked on the server; a bad field is named in the error.
    category: validation
    applies_to: Every request body and query parameter
    trigger: Any request with input
    logic: IF a required field is missing or invalid THEN refuse and name each bad field; unknown fields are ignored.
    violation_behaviour: 422 with each bad field named in error.fields.
    source: NFR3; AC1.4.1, AC1.4.3
  - id: BR1.7
    statement: Every error has one body shape and never shows an internal error.
    category: policy
    applies_to: Every error response
    trigger: Any refusal or unexpected failure
    logic: Body is {error: {code, message}} with fields (422) or conflicts (409) when they apply; an unexpected failure returns 500 with a generic message and logs no personal data.
    violation_behaviour: No stack trace, SQL text or internal name reaches the client.
    source: NFR3; AC1.4.2, AC1.4.4, AC1.4.5
  - id: BR1.8
    statement: Logs never hold a password, a token or personal data.
    category: constraint
    applies_to: All log output
    trigger: Any log write
    logic: IF a value is a password, token or personal data THEN it is not written.
    violation_behaviour: The log line is written without the value.
    source: NFR10; AC1.2.5; AC1.6.5
  - id: BR1.9
    statement: Dhaka time is UTC+6 with no daylight saving, and the day starts at 00:00 Dhaka time.
    category: calculation
    applies_to: domain_shared Dhaka time core
    trigger: Any time or day comparison
    logic: dhaka_now = UTC now + 6 hours; the Dhaka calendar day runs from 00:00 to the next 00:00 Dhaka time.
    violation_behaviour: Not applicable; this is a fixed calculation.
    source: FR6.1; FR6.2; A4; NFR4
  - id: BR1.10
    statement: Times are compared to the minute; seconds are ignored.
    category: calculation
    applies_to: domain_shared minute normalization
    trigger: Any time sent for a check
    logic: normalize_minute(t) = t with seconds set to 0 (truncated, Dhaka time).
    violation_behaviour: Not applicable; this is a fixed calculation.
    source: FR2.2; SRS 3.9; AC3.2.2
  - id: BR1.11
    statement: Secrets never reach Git; the example file lists every setting with fake values only.
    category: constraint
    applies_to: Repository and .env.example
    trigger: Commit or review of project files
    logic: IF a file holds a real secret THEN it is excluded from Git; .env.example holds fake values for every setting.
    violation_behaviour: The file is excluded or the value is replaced with a fake value.
    source: NFR11; AC1.6.4
  - id: BR1.12
    statement: The schema comes from migrations only, and seed data (one manager, several salespeople) loads at first start.
    category: policy
    applies_to: Database schema and seed
    trigger: Application start
    logic: IF the schema is out of date THEN run migrations; IF no users exist THEN load the seed users.
    violation_behaviour: The application does not start with a schema changed by hand.
    source: NFR5; AC1.1.3, AC1.1.4
  - id: BR1.13
    statement: The screen shows plain labels, works from the keyboard alone and fits a 375 px width.
    category: policy
    applies_to: Base screen and login page
    trigger: Any page load
    logic: Every main page is reachable by keyboard; content is readable at 375 px with no cut-off.
    violation_behaviour: The screen is not released until the check passes.
    source: NFR8; NFR9; AC1.5.1, AC1.5.2, AC1.5.3
  - id: BR1.14
    statement: Names and text are stored and shown exactly as entered, including Bangla characters; a search matches the text as written.
    category: constraint
    applies_to: AppUser.full_name and all free text in U1
    trigger: Save or display
    logic: Text is stored in UTF-8 and returned unchanged; a search compares the characters as written.
    violation_behaviour: Text is refused only when it breaks BR1.6.
    source: NFR8; AC1.5.4, AC1.5.5
  - id: BR1.15
    statement: The test command writes a coverage report per part, and the thresholds are not lowered.
    category: policy
    applies_to: Test command
    trigger: make test
    logic: Report line coverage for the API and the web screen; API must reach 80% and web 65%.
    violation_behaviour: The test command fails below the threshold.
    source: NFR6; AC1.6.1, AC1.6.2, AC1.6.3
```

## Rules summary

| Rule | Category | Applies to | Source |
|---|---|---|---|
| BR1.1 | authorization | AppUser login | A1, US1.2 |
| BR1.2 | constraint | password storage | NFR2 |
| BR1.3 | authorization | protected routes | NFR2 |
| BR1.4 | policy | check order 401, 403, 404 | NFR2 |
| BR1.5 | authorization | role and ownership on the server | FR5.1, FR5.2 |
| BR1.6 | validation | every input | NFR3 |
| BR1.7 | policy | error body shape | NFR3 |
| BR1.8 | constraint | logs | NFR10 |
| BR1.9 | calculation | Dhaka time core | FR6.1, FR6.2 |
| BR1.10 | calculation | minute normalization | FR2.2 |
| BR1.11 | constraint | secrets | NFR11 |
| BR1.12 | policy | schema and seed | NFR5 |
| BR1.13 | policy | screen | NFR8, NFR9 |
| BR1.14 | constraint | text as entered | NFR8 |
| BR1.15 | policy | coverage | NFR6 |
