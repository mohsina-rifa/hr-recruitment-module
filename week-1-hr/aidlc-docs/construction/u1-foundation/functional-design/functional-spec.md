# Functional Specification — u1-foundation

BMAD agent: Architect (Winston)

U1 implements US1.1–US1.5 from `stories.md`, as assigned in `unit-of-work-story-map.md` and described in `unit-of-work.md`. The sources are `requirements.md`, `components.md` and `contract-summary.md`. This file is the source of truth for U1's workflows and state transitions. The data shapes are in `entities.md` and the rules in `rules.md`.

## Workflows

### W1. Start and seed (US1.1)
1. `docker compose up` starts PostgreSQL. The app waits for the database to be healthy (BR1.1).
2. Migrations run, including `btree_gist` for later Units.
3. When `SEED_ON_START=true`, the seed runs (BR1.2). It never deletes or updates rows.
   - Users are created only if their email is absent.
   - Jobs, and later applications, are created only if no job exists at all. Editing a seeded job, even its title, therefore never leads to a duplicate on restart.
   - Each record is created through its owning area's service, imported inside the command.
4. The app serves `/api/v1/health` (BR1.5). From U2 it also serves the job list at `/`; until then AC1.1.1 is covered by the interim release check.

### W2. Sign in and sign out (US1.2)
1. The sign-in page sets the CSRF cookie.
2. The person posts their email and password with the token. A missing or wrong token answers 403, and no session is created (BR2.3).
3. The email is NFC-normalised, trimmed and lower-cased, then looked up.
   - Unknown email, wrong password or an inactive user all answer 401 with one general message (BR2.2).
4. On success, a session starts. A recruiter goes to `/recruiter/` and an interviewer to `/my/interviews` (BR2.1).
5. Sign-out ends the session with 204. Later staff calls answer 401 (BR2.4).
6. No log line holds the email, name or password (BR2.5).

### W3. Every staff request (US1.3)
1. If there is no session:
   - API calls answer 401 `not_authenticated` (BR3.1).
   - Pages redirect to `/login` (BR3.2).
2. If the caller has the wrong role, the answer is 403 `forbidden` and nothing changes (BR3.3).
3. Records outside the caller's scope answer 404.
4. Any unexpected error answers 500 `server_error` with a request id and no stack trace (BR3.4).

### W4. Create and edit a Draft (US1.4)
1. The recruiter posts the job fields. Validation follows BR4.2: any failure answers 422 naming every failing field.
2. The job is saved as `draft` and returned with 201 (BR4.1).
3. Edits use PATCH (BR4.4).
   - If `openings` changes, the job row is locked first. Then `hired_count(job_id) + reserved_count(job_id, now)` is read, and a lower value is refused with 422 `openings` (BR4.7; both counts are 0 in U1).
   - If the job is Published and the deadline changes, BR5.2 applies.
4. The jobs list is paged (BR4.5). An empty list shows the "no jobs yet" message with the create action (BR4.6).
5. Draft jobs never appear in the public query (BR4.3). In U1, `public_jobs(now)` returns Published jobs whose deadline is today or later in Dhaka, newest published first; u2-public-jobs adds the openings ("full") check, the is-open rule `job_is_open` and the closed-job rules.

### W5. Publish (US1.5)
1. A recruiter posts publish. The job row is locked.
2. If the status is not `draft`, the answer is 409 `conflict` (BR5.3).
3. If `deadline < dhaka_date(now)`, the answer is 422 `deadline` and the job stays Draft (BR5.1).
4. Otherwise, `status = published` and `published_at = now`. An audit entry `job.published` is written in the same transaction (BR5.4).

## State machine: Job (U1 part)

```mermaid
stateDiagram-v2
  [*] --> draft: create (BR4.1)
  draft --> draft: edit (BR4.4)
  draft --> published: publish, deadline >= today in Dhaka (BR5.1)
  published --> published: edit, deadline not in the past (BR5.2)
  published --> published: publish again refused 409 (BR5.3)
```

Text fallback: a job is created as draft and can be edited. Publishing moves it to published only when its deadline is today or later in Dhaka. A published job can be edited, but its deadline can't move into the past, and publishing it again answers 409. Closing and reopening are added in U2.

## Entity relationships (derived from entities.md)

```mermaid
erDiagram
  USER ||--o{ AUDIT_ENTRY : acts
  JOB ||--o{ AUDIT_ENTRY : "is target of"
```

Text fallback: a User acts in many AuditEntries, and a Job can be the target of many AuditEntries, linked by `target_type` and `target_id` rather than a foreign key.

## Rules summary (derived from rules.md)

| Rules | Story |
|---|---|
| BR1.1–BR1.6, BR6.1–BR6.3 | US1.1 |
| BR2.1–BR2.6 | US1.2 |
| BR3.1–BR3.4 | US1.3 |
| BR4.1–BR4.7 | US1.4 |
| BR5.1–BR5.4 | US1.5 |

## Deferred criteria

| Criterion | Rule | Named test written in | Interim test in U1 |
|---|---|---|---|
| AC1.1.1 | BR1.1 | u2-public-jobs (US2.1) | Release check: app and database start, migrations run, health answers |
| AC1.1.2 | BR1.2 | u6-offers (US6.1) | Seed test for the U1 data and idempotency |
| AC1.4.7 | BR4.3 | u2-public-jobs (US2.3) | Unit test that the public query excludes drafts |
| AC1.5.1 | BR5.1 | u2-public-jobs (US2.1) | Publish API test and a public-query unit test |

## Screens (U1)

U1 has three screens:
- The `/login` page.
- The recruiter screen shell at `/recruiter/`, with the jobs panel: list, create and edit form, publish button, and the loading, empty and error states.
- The interviewer shell at `/my/interviews`; its content arrives in U5.

Forms keep their answers when there are errors, and show each message next to its field. All screens use real labels, work with the keyboard, and are readable on a phone.
