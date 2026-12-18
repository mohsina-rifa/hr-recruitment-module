# Functional Specification — u2-public-jobs

BMAD agent: Architect (Winston)

U2 implements US2.1–US2.5 from `stories.md`, as assigned in `unit-of-work-story-map.md` and described in `unit-of-work.md`. Sources: `requirements.md`, `components.md`, `contract-summary.md` and the answers in `functional-design-questions.md`. This file is the source of truth for U2's workflows and state transitions; data shapes are in `entities.md` and rules in `rules.md`.

## Workflows

### W1. Browse open jobs (US2.1)
1. A job seeker opens `/`. The server renders the page complete, with no JavaScript needed (BR4.4).
2. The query string is read and validated: `page`, `page_size`, `ordering` (BR2.2, BR2.3). Any failure answers 422 naming the field; the page shows the message beside the form.
3. Only open jobs are selected, in the database and before paging: published, before the cutoff, and hired < openings through one grouped count (BR1.1, BR2.1). `job_is_open(job, now, hired)` gives the same answer for a single job page and for apply. Hired is still 0 until U4.
4. Jobs are ordered newest published first, then by id (BR2.1), and paged with the total count.
5. With no open jobs, the empty-state message is shown (AC2.1.5). On a server failure, the plain error page is shown (BR4.4).

### W2. Search and filter (US2.2, US2.3)
1. The search form submits by GET, so every field is in the URL (BR3.7).
2. Fields are validated: `q` length (BR3.2), `employment_type` (BR3.4), salary ends (BR3.6). Failures answer 422 naming the field; the form keeps its values.
3. Filters combine with AND: keyword (BR3.1), department and location (BR3.3), type, salary overlap (BR3.5). Then W1 steps 3–4 apply.
4. Department and location are offered as lists of the distinct values among open jobs.

### W3. Read a job (US2.3)
1. A job seeker opens `/jobs/{id}`. Draft or unknown → 404 page with a link back to the list (BR4.1).
2. The open state and `closed_reason` are computed (BR1.1, BR1.2).
3. Open → full details and the apply form (the form posts to U3's endpoint). Not open → full details, a notice in words at the top, no apply form (BR4.2).
4. All job text is escaped (BR4.3).

### W4. Deadline closing (US2.4)
1. No background job runs. Every read compares `now` with 18:00 UTC on D (BR1.3).
2. At 17:59:59 UTC on D the job is open; from 18:00:00 UTC it is closed and left out of the list.
3. U3's apply calls `job_is_open` under the job row lock and answers 409 when closed (BR1.1).
4. Existing applicants of a closed job continue through the pipeline (BR1.4; the moves are built in U4).

### W5. Close now (recruiter)
1. The recruiter posts close. Not signed in → 401; interviewer → 403 (BR5.5).
2. The job row is locked (lock order: job first).
3. Checks run in the order of BR5.5 (401, 403, 403 csrf_failed, 404). Draft or already closed → 409. Published → `status = closed` and audit `job.closed` in the same transaction (BR5.1).

### W6. Reopen (US2.5)
1. The recruiter posts reopen with `deadline` and optional `openings`. 401/403 as in W5 (BR5.5).
2. The job row is locked.
3. Checks run in the order of BR5.5 (401, 403, 403 csrf_failed, 404). If the job is draft or still open → 409 (BR5.2). A published job that is full is not open, so it reaches step 4.
4. `deadline < dhaka_date(now)` → 422 `deadline` (BR5.3). The openings check reads `hired_count(job_id)` and `reserved_count(job_id, now)` under the lock → 422 `openings` when it fails (BR5.4).
5. Otherwise `status = published`, the new deadline (and openings), `published_at = now`, and audit `job.reopened` with details `{status: {from, to}, deadline: {from, to}}`, plus `openings: {from, to}` only when openings changed, in the same transaction (BR5.2).

## State machine: Job (with U2)

```mermaid
stateDiagram-v2
  [*] --> draft: create (U1)
  draft --> published: publish (U1)
  published --> closed: close now (BR5.1)
  published --> published: deadline cutoff passes, reads as closed (BR1.3)
  published --> published: reopen after cutoff (BR5.2)
  closed --> published: reopen (BR5.2)
```

Text version: draft → published by publish; published → closed by "close now"; a published job past its cutoff stays `published` in storage but reads as closed; reopen takes a closed job, or a published job past its cutoff, back to an open published job. Draft and open jobs cannot be closed twice or reopened (409).

## Entity relationships (derived from entities.md)

```mermaid
erDiagram
  JOB ||--o{ AUDIT_ENTRY : "target of"
  JOB ||--|| JOB_OPEN_STATE : "derives"
```

## Rules summary (derived from rules.md)

| Rules | Stories |
|---|---|
| BR1.1–BR1.4 | US2.1, US2.3, US2.4 |
| BR2.1–BR2.3 | US2.1 |
| BR3.1–BR3.7 | US2.2, US2.3 |
| BR4.1–BR4.4 | US2.1, US2.3 |
| BR5.1–BR5.5 | US2.5 |
| BR6.1 | US2.1 (seed) |

## Carried in and out

| Item | From/To | Test |
|---|---|---|
| AC1.1.1 (job list answers at `/`) | from U1 | Named page test for `/` |
| AC1.4.7 (drafts not public) | from U1 | Named page and search test |
| AC1.5.1 (published job appears in list) | from U1 | Named list test |
| `job_is_open`, NFC keyword search | from U1 review | BR1.1, BR3.1 unit tests |
| AC2.3.5, AC2.5.3 (full job; reopen refused when full) | to U6 | U2 unit tests with an injected hired count; named tests in U6 |
| AC2.4.5 (moves after closing) | to U4 | Named test in U4 |
| AC2.4.1, AC2.4.2, AC2.5.4 (applying at the cutoff) | U2 rule, U3 endpoint | U2 rule unit tests at 17:59:59 and 18:00:00 UTC; U3 adds the apply API tests |

## Screens (U2)

- Public job list `/`: search form (keyword, department and location lists, type, salary min and max), results with title, location, department, type, salary and deadline, pager, empty state, error page.
- Public job page `/jobs/{id}`: details, closed or full notice in words, apply form slot (filled in U3), 404 page with a link back.
- Recruiter jobs panel (U1) gains "Close now" and "Reopen" (deadline, optional openings) actions with their error messages.

All pages are server-rendered, readable at 360 px without sideways scrolling, usable with the keyboard, and show state in words, not colour alone.
