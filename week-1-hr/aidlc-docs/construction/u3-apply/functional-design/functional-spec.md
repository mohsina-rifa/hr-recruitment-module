# Functional Specification — u3-apply

BMAD agent: Architect (Winston)

Implements US3.1–US3.4 from `stories.md`, and runs the apply-level checks of AC2.4.1 and AC2.4.2 that U2 left to this Unit. AC3.2.2 and AC3.2.3 (apply again after Rejected or Withdrawn) are covered here by the database constraint for every step; their named tests are written in U4, which provides those steps. AC3.1.4 is tested here on the saved name and the confirmation; its "shown to the recruiter" half is checked again when U4 builds the recruiter screen. Rules are in `rules.md`, data in `entities.md`.

## Workflows

### W1. Apply through the API (`POST /api/v1/public/jobs/{id}/applications`, multipart)

1. Check the CSRF token; missing or wrong answers 403 `csrf_failed` (BR1.4).
2. Find the job; missing or draft answers 404 `not_found` (BR1.1).
3. Check full name, email and CV together; any failure answers one 422 `validation_error` naming each bad field (BR2.1, BR2.2, BR2.4, BR4.1, BR4.2).
4. Start one transaction and take the job row lock (lock order job → application).
5. Read the hired count and check `job_is_open(job, now, hired)`; not open answers 409 `conflict` (BR1.1).
6. Write the CV under a generated name in private storage and register its deletion if the transaction does not commit (BR3.3, BR4.3).
7. Insert the application with step applied, the snapshot and `email_key` (BR1.2, BR1.3). The `one_application_per_person` constraint turns a duplicate, including one arriving at the same moment, into 409 `duplicate_application` (BR3.1).
8. Commit and answer 201 with the application id, step and created time. On any refusal after step 6 the file is deleted (BR3.3).

Notes for W1:
- The insert runs in a savepoint so the constraint error can be turned into 409 while the transaction ends cleanly; the file is deleted in the same failure path, and a file written by a process that crashed before commit is an orphan with no application row, never reachable, which a later Unit may sweep.
- Any error raised while reading the file as PDF or DOCX counts as "not readable" and answers 422 naming `cv`, never 500.
- Requests larger than the 5 MB CV limit plus a small allowance for the text fields are refused before the file is read, with 422 naming `cv`.
- The private CV folder is set by an environment setting and lives on a persistent volume, outside the static and media folders served to the public.

### W2. Apply from the job page without JavaScript

1. The job page of an open job shows the form with full name, email and CV (BR2.3, BR5.3).
2. The form posts multipart to `/jobs/{id}/apply`, a page view owned by Applications that calls the same `ApplyService` as W1.
3. On success it redirects (303) to the job page, which shows the confirmation in place of the form once (BR5.4).
4. On 422 or 409 the job page is shown again with that same status code with the typed name and email, each message beside its field, an error summary linking to the fields, and focus on the first field in error (BR5.2).

### W3. Apply from the job page with JavaScript

1. On submit the browser checks the chosen file: more than 5 MB, or not `.pdf` or `.docx`, shows the message beside the CV field and sends nothing (BR5.1).
2. Otherwise the form is sent to the API; the button shows a sending state and is disabled until the answer arrives (BR5.3).
3. On 201 the confirmation replaces the form (BR5.4). On 422 or 409 the answers stay, the messages go beside their fields and focus moves to the first field in error (BR5.2).

### W4. Seed

On start with `SEED_ON_START=true` and no application in the database, create a few invented applications at step applied on seeded open jobs through `ApplyService`, using small real PDF and DOCX files. If any application exists, nothing is added, changed or deleted (BR6.1).

## State machine

U3 only creates `Application` at `applied`. The full pipeline (FR4.1: Applied → Screening → Interview → Offer → Hired, with exits Rejected and Withdrawn) is moved by U4.

```mermaid
stateDiagram-v2
    [*] --> applied: apply (U3)
    applied --> screening: U4
    applied --> rejected: U4
    applied --> withdrawn: U4
```

Text fallback: apply creates an application at `applied`; every later move belongs to U4.

## Entity relationships (derived from `entities.md`)

```mermaid
erDiagram
    JOB ||--o{ APPLICATION : "receives"
    APPLICATION {
        int id
        string full_name
        string email
        string email_key
        string cv_file
        string cv_original_name
        string cv_type
        int cv_size
        int snapshot_salary_min
        int snapshot_salary_max
        string snapshot_employment_type
        string step
        string rejected_from
        int version
        datetime created_at
    }
```

Text fallback: one job has many applications; each application belongs to one job and is unique per job and `email_key`.

## Rules summary (derived from `rules.md`)

| Rule | In short |
|---|---|
| BR1.1 | Only open jobs; draft or missing 404, closed, past cutoff or full 409 |
| BR1.2 | New application at step applied, 201 |
| BR1.3 | Salary and type snapshot, never changed |
| BR1.4 | CSRF first, 403 |
| BR2.1–BR2.4 | Name 1–150, email ≤ 254 with @, three fields only, all bad fields in one 422 |
| BR3.1–BR3.3 | Once per job and email key at any step, 409; other jobs fine; no file left behind |
| BR4.1–BR4.3 | 1 byte to 5 MB; real PDF (opens, ≥ 1 page, no password) or DOCX; private storage |
| BR5.1–BR5.4 | Browser pre-check, answers kept, works without JavaScript, confirmation replaces form |
| BR6.1 | Seed applications through the service, only when none exist |
