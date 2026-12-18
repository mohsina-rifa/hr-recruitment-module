# CRM Project 2, Sales Follow-ups: Architecture

BMAD agent: Architect (Winston)
Status: version 1.1, approved by the user (2026-12-18) with four clarifications: lock ordering (ADR-9), minute normalization (ADR-3 and ADR-9), make targets with no manual setup (section 6), and dependency pinning during Foundation (section 7). The personas follow in the next step.
Companion files: `../requirements/srs.md` (requirements), `erd.md` (data model).

## 1. Summary

One web application at the repository root. A Django project serves the REST API (Django REST Framework), the screen (Django Templates with Alpine.js under its CSP build) and the static files (WhiteNoise, Gunicorn). One PostgreSQL 17 database holds all records. Docker Compose runs the two services. No other service is added.

The rules that matter most are enforced by the database, not only by code:
- Scheduling clashes (FR2.3, NFR1): a partial unique index.
- Terminal follow-ups (FR3.3): a trigger refuses any change to a Done or Cancelled row.
- History (FR8.2): a trigger refuses any update or delete of history rows.
- Atomic reassignment (FR5.4): one transaction with row locks, backed by the same unique index.

## 2. Diagram

```mermaid
flowchart LR
    subgraph Browser
        U[Salesperson or manager]
        UI[Screen: Django Templates + Alpine.js CSP]
    end
    subgraph Compose[docker compose]
        subgraph WEB[web service: Gunicorn]
            WS[WhiteNoise static files]
            API[DRF API: /api/...]
            APP[Domain services: leads, follow-ups, time, statistics]
            TPL[Template views]
        end
        subgraph DB[db service: PostgreSQL 17]
            T1[(lead, follow_up, lead_event, app_user)]
            C1{{Partial unique index: planned clash}}
            TR{{Triggers: terminal lock, append-only history}}
        end
    end
    U --> UI
    UI --> TPL
    UI -->|fetch JSON, session cookie| API
    TPL --> APP
    API --> APP
    APP -->|one transaction, row locks| T1
    T1 --- C1
    T1 --- TR
    WS --> UI
```

### Text fallback of the diagram

- The browser loads the screen (Django Templates, Alpine.js CSP) from the web service. Static files come from WhiteNoise in the same service.
- The screen calls the REST API (JSON, session cookie). Template views call the same domain services directly, so the rules are written once.
- Domain services handle leads, follow-ups, Dhaka time, weekly statistics and history. Each write runs in one database transaction.
- The web service talks to the PostgreSQL 17 database service only.
- The database holds the tables lead, follow_up, lead_event and app_user. A partial unique index blocks clashes. Triggers block changes to terminal follow-ups and any change to history.

## 3. Technology Decisions (ADR form)

The stack is fixed by the approved PRD (section 7.1). The decisions below cover how it is used.

### ADR-1 One Django application, not separate frontend and API services

- **Context**: one application with an API, a database and a simple screen (C1). No team split is required.
- **Decision**: one Django project with DRF for the API and Django Templates for the screen, sharing the domain services.
- **Consequences**: one deploy unit, one test suite, one Docker service for the app. The screen and the API cannot drift, because both call the same services.
- **Alternatives rejected**: a separate single-page frontend (a second build, a second test stack, CORS and token handling; none is required by the requirements). Microservices (one bounded context does not justify them).

### ADR-2 Session authentication with CSRF protection, no token service

- **Context**: NFR2 needs server-side role and ownership checks. The screen and the API run on the same origin.
- **Decision**: Django sessions with a secure cookie; CSRF protection on unsafe methods; passwords hashed with Django's default hasher (NFR2).
- **Consequences**: no token issuance, rotation or storage in the browser. Logout invalidates the session server-side.
- **Alternatives rejected**: JWT (adds token lifecycle code with no requirement behind it). An external identity provider (not in scope; A1 says email and password).

### ADR-3 Clash rule enforced by a partial unique index (FR2.3, NFR1)

- **Context**: two concurrent requests for the same owner, date and minute must not both succeed. Application checks alone race.
- **Decision**: `scheduled_at` is stored in UTC, always on a whole minute. A unique index on `(owner_id, scheduled_at)` applies `WHERE status = 'planned'`. The Dhaka date and minute map 1:1 to the UTC minute because Dhaka has no daylight saving (A4), so the index matches the rule exactly.
- **Consequences**: the database refuses the second insert. The service catches the integrity error and returns 409 naming the existing follow-up. The application check runs first to name the clash; the index is the guarantee.
- **Clarification (2026-12-18)**: the requested start time is normalized to the whole minute (seconds set to zero, in Dhaka time) before any check, so the index and the checks compare the same value. See ADR-9.
- **Alternatives rejected**: an application-level lock only (races between processes). A serializable isolation level for every request (slower, and still needs the index to name the clash).

### ADR-4 Atomic reassignment in one transaction with row locks (FR5.4)

- **Context**: a reassignment moves several Planned follow-ups. Either all move or none.
- **Decision**: in one transaction, lock the lead row, then the moving and receiving Planned follow-up rows in ascending id order (`SELECT ... FOR UPDATE ORDER BY id`; the order is ADR-9), check each moving follow-up for a clash, then update the owner of all of them. If the index still refuses a row, the whole transaction rolls back and the response is 409 naming every clash found.
- **Consequences**: no partial change is possible. Two reassignments into the same owner serialize on the row locks.
- **Alternatives rejected**: moving follow-ups one by one (partial change on failure).

### ADR-9 Lock ordering and minute normalization across scheduling, rescheduling and reassignment (FR2, FR3.4, FR5.4, NFR1)

- **Context**: three operations write the same follow-up rows: scheduling, rescheduling and reassignment. Taking locks in different orders can deadlock, and times with seconds can slip past a minute-based check.
- **Decision**:
  1. Every such transaction locks the lead row first, then the Planned follow-up rows it needs in ascending id order (`SELECT ... FOR UPDATE ORDER BY id`), then performs its check and write. The full rule is SRS section 3.9.
  2. Requested times are normalized to the whole minute (seconds and fractions set to zero, Dhaka time) before any check and before storage.
- **Consequences**: the three operations cannot deadlock with each other, because they always acquire locks in the same order. Checks and the unique index compare the same minute value. The implementation has one shared helper for locking and one for normalization, so no route can skip them.
- **Alternatives rejected**: a single advisory lock per owner (serializes unrelated leads of one owner and hides the rule in a second mechanism). Rounding times up or down instead of truncating (silently moves the user's requested minute; truncation is the stated rule and is easy to explain).
- **Tests**: 10:30:45 and 10:30:00 clash; concurrent reassignment and reschedule into the same slot complete without deadlock, with one success per conflicting pair.

### ADR-5 Terminal immutability and history by database triggers (FR3.3, FR8.2)

- **Context**: terminal follow-ups must never change (FR3.3). History must be append-only (FR8.2). Application code alone can be bypassed by a later change.
- **Decision**: a `BEFORE UPDATE` trigger on `follow_up` raises an error when the old status is Done or Cancelled. `BEFORE UPDATE` and `BEFORE DELETE` triggers on `lead_event` raise an error. The service maps the error to 409 (follow-up) or refuses the request (history).
- **Consequences**: the rules hold for every writer, including migrations and manual SQL. The service still checks the status first to return a clear 409 without relying on the error text.
- **Alternatives rejected**: application-only checks (bypassable). Row-level security (more setup for the same effect).

### ADR-6 Time: UTC storage, Dhaka display and rules (NFR4, FR6)

- **Context**: Dhaka is UTC+6 with no daylight saving (A4). Day rules are Dhaka calendar days.
- **Decision**: store timestamps in UTC (`timestamptz`). Convert to `Asia/Dhaka` (zoneinfo) for display and for day, week and minute rules in one time module. The weekly window (FR7.2) is computed in Dhaka time, then converted to UTC for the query on the completion timestamp.
- **Consequences**: one place holds the day rules; tests can fix the clock.
- **Alternatives rejected**: storing Dhaka local time (mixes zones and breaks the UTC index mapping).

### ADR-7 Weekly statistics computed on read (FR7)

- **Context**: counts are needed per salesperson and are small (one team).
- **Decision**: compute Overdue and Done-this-week counts with a query when the manager opens the team page. No cached table.
- **Consequences**: always correct. If the data grows, an index on `(owner_id, status, completed_at)` is added then; not now.
- **Alternatives rejected**: a materialized summary table (a second source of truth with no requirement behind it).

### ADR-8 Paging by offset with a stable order (NFR7)

- **Context**: lists can grow; page 1, 2 and 3 must be stable.
- **Decision**: default page size 50, `page` parameter, order by scheduled time then ID.
- **Consequences**: simple and deterministic for the 120-item test.
- **Alternatives rejected**: cursor paging (not needed at this size).

## 4. Components

| Component | Responsibility | Requirements |
|---|---|---|
| accounts | Users, roles, login, session, password hashing | A1, NFR2, NFR10 |
| leads | Lead create, assign, reassign, list, detail | FR1, FR5 |
| followups | Plan, Done, cancel, reschedule, clash checks, worklist views | FR2, FR3, FR4 |
| timekeeping (module inside followups) | Dhaka day and minute rules, weekly window | FR6, FR7.2, NFR4 |
| statistics (module inside followups) | Overdue and Done-this-week counts | FR7 |
| history | Writes history events; reads lead history | FR8 |
| web | Template views and the API routes | NFR9, NFR7 |

The application is one Django project with apps `accounts`, `leads`, `followups` and `history`. Shared rules live in the domain services, not in views.

## 5. Security

- Role and ownership checks on every route, on the server (NFR2). The check order is: authentication (401), role (403), ownership (404).
- Every input is validated (NFR3); outputs escape text by default (Django templates).
- Passwords are hashed; no secret in code; `.env.example` holds fake values (NFR11).
- Logs: no passwords, tokens or personal data (NFR10). Request logging records method, path, status and user ID only.
- Dependency audit: `make audit` runs pip-audit for Python and npm audit for JavaScript. The lock files are committed (team practice).

## 6. Runtime and Local Run

- `docker compose up` builds the web image and starts the PostgreSQL 17 database. The web service waits for a database health check.
- The web container runs migrations, loads seed data at first start, then starts Gunicorn. WhiteNoise serves static files.
- Each part that needs an image has a Dockerfile, and a `.dockerignore` beside it covers `.git` and `.env`.
- Makefile targets: `install` (creates the Python virtual environment and installs the pinned packages, and installs the pinned Node packages), `test` (pytest with coverage, Vitest with coverage, Playwright), `lint` (Ruff, djLint, ESLint), `audit` (pip-audit, npm audit).
- Clean-environment rule (clarification, 2026-12-18): `make install` and `make test` need no manual database and no manual environment setup. `make test` starts the Compose `db` service, waits for its health check, creates the test database, and copies `.env.example` to `.env` when `.env` is missing. The only prerequisites are Docker, Python 3.13 and Node.js.
- Each target is run on a fresh clone as the acceptance check for NFR5.

## 7. Dependency Pinning

- Python packages: pinned in a lock file committed to the repository. Direct packages named: Django 5.2 LTS, djangorestframework, drf-spectacular, psycopg, gunicorn, whitenoise, pytest, pytest-django, pytest-cov, ruff, djlint, pip-audit.
- JavaScript packages: pinned in `package-lock.json`. Direct packages named: alpinejs (CSP build), vitest, @vitest/coverage-v8, @playwright/test, eslint.
- Python 3.13 and PostgreSQL 17 are the runtime versions, set in the Dockerfile and the Compose file.
- The exact version numbers are chosen and recorded in the lock files during Foundation implementation (Epic 1), not before. The versions must be mutually compatible (for example Django 5.2 LTS with the DRF, drf-spectacular and pytest-django releases that support it, and Alpine.js with its CSP build). This document does not state version numbers, so it cannot go out of date.

## 8. Testing Architecture

- Unit tests (`tests/unit`): business rules without the database or the network (team practice). Dhaka time, weekly window, status rules.
- API tests (`tests/api`): each endpoint once with good input and once with bad input, checking status and body.
- Database tests (`tests/db`): the partial unique index, the terminal trigger, the history trigger, and the atomic reassignment, against a real PostgreSQL 17 database started by Compose.
- Screen unit tests (Vitest, `web/tests`): Alpine.js components, no network.
- Browser tests (Playwright, `e2e/`): the three main flows at 375 px, keyboard only. The Playwright configuration starts the app it tests.
- Coverage: API at least 80% line coverage; web at least 65%; reported per part by `make test` (NFR6).

## 9. Repository Layout (decision for the Architect)

One application at the repository root, in the course's one-stack form.

```
week-2-crm/
  Makefile                  install, test, lint, audit
  Dockerfile                web image
  .dockerignore             .git, .env
  docker-compose.yml        web and db services
  .env.example              every setting, fake values
  pyproject.toml            Python project, Ruff and pytest configuration
  requirements.lock         pinned Python packages
  package.json              JavaScript packages and scripts
  package-lock.json         pinned JavaScript packages
  crm/                      Django project settings and URLs
  accounts/ leads/ followups/ history/   Django apps
  web/                      templates, Alpine.js components, Vitest tests
  tests/unit/ tests/api/ tests/db/       Python tests
  e2e/                      Playwright configuration and tests
  SUBMISSION.md             hand-in form (deferred, per decision)
  aidlc-docs/               business documents (committed)
  _bmad/                    BMAD agent folder (committed)
```

The Python project name, the folder names and the exact file names are the Architect's choices; the layout above is the proposed starting point.

## 10. Open Items

- Exact dependency versions: recorded in the lock files at project setup (section 7).
- OQ2 and OQ3 from the PRD remain open.

## 11. Architect Checklist Result

The architect checklist was run once against this design and the SRS. Items that do not apply to a back-end and screen project (frontend-only items 3.2, 4 and 7.3) are marked not applicable. Items about the frontend-to-backend contract are covered by the API table in the SRS.

| Category | Status | Notes |
|---|---|---|
| 1. Requirements alignment | PASS | Every FR and NFR maps to a component and a test (SRS section 7). |
| 2. Architecture fundamentals | PASS | One application; clear separation between views, domain services and data. |
| 3. Technology stack and decisions | PASS | Stack fixed by the PRD; each choice has an ADR with alternatives. |
| 4. Frontend design (screen) | PARTIAL | Screen structure is a page list, not a component design; the Architect's component design follows in the Construction stage. |
| 5. Resilience and operations | PASS | Health check on the database; migrations on start; no queue needed. |
| 6. Security | PASS | Session auth, server-side checks, hashing, log rules, audit command. |
| 7. Implementation guidance | PASS | Test layout, Makefile targets and Dockerfile rules are specified. |
| 8. Dependencies and integration | PASS | No external service; pinned lock files; no unnecessary dependency. |

Substantive finding resolved in this draft: the first draft proposed a separate frontend service. It was removed (ADR-1) because the requirements need one application. Another finding resolved: the clash rule had no database guarantee. ADR-3 adds it.

Open for the user: the screen component design is left to Construction (PARTIAL in category 4). No other blocker.
