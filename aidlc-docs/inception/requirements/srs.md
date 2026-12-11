# Acme Digital Recruitment System — Software Requirements Specification (SRS)

BMAD agent: Architect (Winston)

Project: project-2, Recruitment · Based on the BMAD full-stack architecture template, written as the project's SRS.

## Introduction

This document specifies the software design of the Acme Digital recruitment system: the REST API, the database, the public job pages, the recruiter screen and the interviewer view, and how they work together. It is the single technical reference for building and testing the system. It also records every design choice the assignment leaves open ("You decide"), every business decision approved during planning (Q1–Q26), and the reason for each.

It covers back-end and front-end concerns in one document because the system is a small monolith whose hardest rules (one application per person, interviews that never clash, offers within openings, ordered pipeline moves) depend on the API, the database and the screens agreeing exactly.

### Purpose and Scope

- **Purpose:** turn the approved requirements into a buildable, testable design, and record the decisions behind it.
- **In scope:** everything in `requirements.md` FR1–FR8 and NFR1–NFR14 (NFR9 withdrawn).
- **Out of scope:** requisition approval, email, candidate accounts, scorecard templates, a Kanban board (brief); other employment types, a clause rule engine, salary-threshold clauses, Admin or Hiring Manager roles, CV parsing, public holidays, a phone field (approved decisions).

### References

| Document | Location | Role |
|---|---|---|
| Requirements | `aidlc-docs/inception/requirements/requirements.md` | FR/NFR IDs and acceptance criteria (source of truth) |
| BRD | `aidlc-docs/inception/requirements/brd.md` | Business rules BR1–BR22, objectives |
| PRD | `aidlc-docs/inception/requirements/prd.md` | Goals, UI goals, technical assumptions, epic list |
| Decisions Q1–Q26 | `aidlc-docs/inception/requirements/requirements-analysis-questions.md` | Approved business decisions |
| Team practices | `aidlc-docs/inception/practices-discovery/team-practices.md` | Testing, code style, run rules |
| Front-end spec | Not yet written | Produced by the UX Expert later; this SRS uses the PRD's UI goals until then |

### Starter Template or Existing Project

N/A — Greenfield project. No starter template or existing codebase is named in the brief or the PRD. Whether to use a framework's own project generator is decided with the tech stack below and recorded there.

### Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-11 | 0.1 | Introduction drafted | Winston (Architect) |
| 2026-12-11 | 0.2 | High level architecture drafted | Winston (Architect) |
| 2026-12-11 | 0.3 | Tech stack approved (Django + DRF + Templates + Alpine.js + PostgreSQL, test-reporting option (a)); high level architecture revised for one Django app; dependency compatibility checked; python-magic and jsdom dropped | Winston (Architect) |
| 2026-12-11 | 0.4 | Data models drafted | Winston (Architect) |
| 2026-12-11 | 0.5 | Interview clash key confirmed (normalised email across jobs); CV content validation by parsing (pypdf, python-docx); API specification drafted | Winston (Architect) |
| 2026-12-11 | 0.6 | Components drafted | Winston (Architect) |
| 2026-12-11 | 0.7 | Core workflows drafted | Winston (Architect) |
| 2026-12-11 | 0.8 | Database schema drafted | Winston (Architect) |
| 2026-12-11 | 0.9 | Frontend architecture drafted | Winston (Architect) |
| 2026-12-11 | 0.10 | Backend architecture drafted | Winston (Architect) |
| 2026-12-11 | 0.11 | Unified project structure drafted | Winston (Architect) |
| 2026-12-11 | 0.12 | Development workflow drafted | Winston (Architect) |
| 2026-12-11 | 0.13 | Deployment architecture drafted | Winston (Architect) |
| 2026-12-11 | 0.14 | Gunicorn, WhiteNoise and health endpoint approved and checked; reset vs rollback clarified; security and performance drafted | Winston (Architect) |
| 2026-12-11 | 0.15 | Testing strategy drafted | Winston (Architect) |
| 2026-12-11 | 0.16 | Coding standards drafted | Winston (Architect) |
| 2026-12-11 | 0.17 | Error handling strategy drafted | Winston (Architect) |
| 2026-12-11 | 0.18 | Monitoring and observability drafted | Winston (Architect) |
| 2026-12-11 | 0.19 | Decisions record and checklist results added | Winston (Architect) |
| 2026-12-11 | 1.0 | Verified and corrected before finalising: CV cleanup when the transaction fails; expired offers excluded from capacity counts; deadlock and lock-timeout handling; DRF 401 via `SessionAuth.authenticate_header`; Alpine CSP build; idempotent non-destructive seed; 405/415/malformed-body mapping; corrected the CV size-limit note | Winston (Architect) |
| 2026-12-11 | 1.1 | Editing openings cannot go below hired + reserved (job lock, 422 `openings`); explicit CSRF on anonymous login and public applications | Winston (Architect) |

## High Level Architecture

### Technical Summary

The system is a monolith: one Django application and one PostgreSQL database. The Django application has two faces over one shared service layer that owns every business rule: a REST API (Django REST Framework) through which every write passes, and server-rendered pages (Django Templates) for the public job pages, the recruiter screen and the interviewer view. Alpine.js on those pages sends forms to the API over JSON/HTTP and repeats checks for a better experience (CV type and size, required fields), but never decides anything the API does not check again. The database enforces the rules that must hold under simultaneous requests. CV files are stored on local disk outside the web root. Everything runs locally with one command and is tested with one command. This design meets the PRD goals by keeping the hard rules (deadline closing, one application per person, ordered pipeline moves, no interview clashes, offers within openings) in one place — the API and its database transactions — where they can be unit-tested and concurrency-tested.

### Platform and Infrastructure Choice

**Platform:** local machine only, run with Docker Compose (two containers: PostgreSQL and the Django application), or with the stack's own commands documented in the README.
**Key services:** relational database; local file storage for CVs; no email, no queue, no cache, no cloud service.
**Deployment host and regions:** none — the assignment requires a local run checked on a fresh clone.

| Option considered | Verdict | Reason |
|---|---|---|
| Local Docker Compose | Chosen | Matches the assignment's "docker compose up" start; the same setup for the learner and the checker; no cloud account or cost |
| Cloud host (for example AWS or Vercel) | Rejected | Not required by the brief; adds accounts, secrets and cost; the checker runs a fresh clone locally |
| Stack commands only, no Docker | Kept as fallback | Allowed by the assignment if written in the README, but less reproducible across machines |

### Repository Structure

**Structure:** monorepo — one public repository with two parts: `app/` (the Django application: API, templates, Alpine.js files and their Vitest tests) and `e2e/` (Playwright UI tests), listed in `SUBMISSION.md` as `{ path: app, stack: django }` and `{ path: e2e, stack: playwright }`. A root `Makefile` gives `make install` and `make test` for the whole repository.
**Monorepo tool:** none — plain folders and a Makefile are enough for two parts; a monorepo tool would add setup without benefit.
**Committed alongside the code:** `_bmad/` (BMAD framework, with the `.bmad-core` symlink) and `aidlc-docs/` (AI-DLC records). `aidlc/` stays local and Git-ignored.

### High Level Architecture Diagram

```mermaid
flowchart LR
  subgraph Users
    JS[Job seeker<br/>no account]
    RC[Recruiter]
    IV[Interviewer]
  end
  subgraph Browser["Browser"]
    PUB[Public job pages<br/>list, detail, apply]
    REC[Recruiter screen<br/>pipeline, jobs, interviews, offers]
    MYI[My interviews]
    ALP[Alpine.js behaviours]
  end
  subgraph App["Django application (monolith)"]
    TPL[Django Templates<br/>page views]
    API[DRF REST API /api/<br/>every write]
    AUTH[Session sign-in<br/>and role checks]
    SVC[Service layer<br/>business rules]
    AUD[Audit trail]
  end
  DB[(PostgreSQL<br/>constraints, locks, transactions)]
  FS[[CV file storage<br/>outside web root]]
  JS --> PUB
  RC --> REC
  IV --> MYI
  PUB & REC & MYI -- HTML pages --> TPL
  ALP -- JSON over HTTP --> API
  TPL --> AUTH
  API --> AUTH
  AUTH --> SVC
  SVC --> AUD
  SVC --> DB
  AUD --> DB
  SVC --> FS
```

Text fallback: job seekers use the public job pages; recruiters use the recruiter screen; interviewers use "My interviews". Django renders these pages from templates; Alpine.js on the pages sends every write to the DRF REST API over JSON/HTTP. Both the page views and the API check the session sign-in and roles and call one service layer, which applies the business rules, writes the audit trail, and stores data in PostgreSQL and CV files on local disk outside the web root. This diagram is copied to `aidlc-docs/inception/application-design/` with the ERD.

### Architectural Patterns

- **Layered monolith (views/API views → services → models):** page views and DRF views handle HTTP, validation and rendering, services hold business rules, Django models and querysets talk to the database. *Rationale:* business rules can be unit-tested away from the database and the network, as the assignment requires.
- **Pure domain rule functions:** the deadline boundary, pipeline transition table, interval overlap and weekend check, offer reservation count, clause selection and email normalisation are pure functions with no I/O. *Rationale:* each rule gets fast, named unit tests.
- **Database-enforced invariants:** unique constraints, transactions with row locks, and constraint checks guard the rules that simultaneous requests could break. *Rationale:* application checks alone race; the database is the one place every request passes through.
- **State machines for pipeline, offers, interviews and jobs:** each has an explicit allowed-transition table; anything else is refused with 409. *Rationale:* the brief's failures (Applied → Hired, four offers for two posts) are illegal transitions.
- **Append-only audit log:** every pipeline move, offer change and interview cancellation is written in the same transaction as the change and never updated or deleted. *Rationale:* "every move records who made it and when" (FR4.7).
- **REST with one error shape:** resource URLs, standard status codes (422 with field names, 401, 403, 404, 409), paging and filters as query parameters, described by OpenAPI. *Rationale:* NFR1 and NFR10; predictable for the front end and the API tests.
- **Server-side authorisation per object:** every request checks role and ownership; records outside the caller's scope answer 404. *Rationale:* HR module rule "anyone else's answers 404".
- **URL as the source of truth for public search state:** filters, sort and page live in the query string. *Rationale:* searches can be shared, bookmarked and reloaded (FR2.6).


## Tech Stack

Status: **approved by the person on 2026-12-11**, with test-reporting option (a). Exact versions are pinned when each part is created (lock file, `package-lock.json`, the vendored Alpine.js file). Version and compatibility facts were checked against the PyPI and npm registries on 2026-12-11 (see Dependency Compatibility Check); the documentation lookup service was unavailable, so library behaviour was not re-checked against current documentation.

### Shape of the Application

One Django project serves both the REST API and the server-rendered pages; there is no separate single-page app.

- **REST API (Django REST Framework)** under `/api/`: every write (apply, publish, move, schedule, offer, sign-in) goes through it, with one validation and error path (422 naming fields, 401, 403, 404, 409). Described by the committed OpenAPI file.
- **Pages (Django Templates):** public job list and job page, the recruiter screen with its panels, the interviewer's "My interviews" and the sign-in page are rendered on the server from the same service layer the API uses. Public search is a plain GET form, so filters live in the URL without JavaScript.
- **Alpine.js** adds small interactions on top of the rendered pages: checking the CV's type and size before upload, sending forms to the API, showing 422 field errors next to the fields while keeping every answer, confirming destructive actions, and showing only allowed moves. Pages still show their content without it.

### Alternatives Considered

| Decision | Chosen | Alternative | Why chosen |
|---|---|---|---|
| Back end | Django + DRF | Laravel | Person's experience (the assignment requires explaining every line); `django.contrib.postgres` declares exclusion, expression and conditional unique constraints on models; coverage.py needs no extension |
| Front end | Django Templates + Alpine.js | Vue 3 SPA | Person's preference; one app instead of two; no client-side router or build step; filters in the URL come free from GET forms |
| Database | PostgreSQL | MySQL | Exclusion constraint stops overlapping interviews in the database; partial and expression unique indexes; row locks |
| UI tests | Playwright | Cypress | Real browsers incl. phone sizes; its config starts the app; the assignment's example |
| Start | Docker Compose | Stack commands only | Same setup for learner and checker |

### Technology Stack Table

| Category | Technology | Version | Purpose | Rationale |
|---|---|---|---|---|
| Backend Language | Python | 3.13 (Docker image) | API, pages, business rules | Person's experience; 3.13 pinned for library compatibility |
| Backend Framework | Django | 5.2.x LTS (5.2.20 latest on 2026-12-11) | Models, migrations, auth, templates, admin-free | Batteries included; long-term support line |
| API Framework | Django REST Framework | 3.18.x | REST endpoints, serializers, permissions, paging | Standard Django REST toolkit |
| API Style | REST + JSON, OpenAPI 3 | — | Contract for Alpine.js calls and API tests | Assignment requires REST and an OpenAPI file |
| OpenAPI | drf-spectacular | 0.30.x | Generates `openapi.yaml`, committed and checked against the code in tests | Keeps the file matching every endpoint |
| Filtering | django-filter | 26.x | Keyword, department, location, type, salary filters | Declarative, testable |
| Frontend Rendering | Django Templates | (Django) | Public pages, recruiter screen, interviewer view, sign-in | No separate front-end app |
| Frontend Interactivity | Alpine.js CSP build (`@alpinejs/csp`), vendored file | 3.17.6 | Small behaviours on rendered pages | No build step; served from `static/`, no CDN, works offline |
| State Management | URL query string + Alpine local state | — | Search state in the URL; per-form state | No global store needed |
| CSS | Plain CSS with variables | — | One consistent, phone-ready style | No framework; no gradients or emoji icons |
| Database | PostgreSQL | 17 | All data; enforces uniqueness, no overlaps, locks | See database reason below |
| Cache | None | — | — | Not needed at this size |
| File Storage | Local disk, private media folder | — | CV files outside the web root, served only to signed-in recruiters | NFR5 |
| File Type Check | Content check: signature, then parse with pypdf / python-docx | pypdf 7.3.x, python-docx 1.2.x | PDF/DOCX by content, not name | FR3.3 |
| Authentication | Django session auth + DRF SessionAuthentication, CSRF on | (Django) | Recruiter and interviewer sign-in | Same session for pages and API calls; no tokens in the browser; passwords hashed by Django's default hasher |
| Error handling | Custom DRF exception handler | in code | Turns validation errors into **422** with field names; one JSON error shape | DRF's default for validation is 400; the assignment requires 422 |
| Backend Testing | pytest + pytest-django + pytest-cov (coverage.py) + django-coverage-plugin | current | Unit, API, concurrency and view tests; Python and template coverage | No extension needed; coverage report for the app part |
| Frontend (JS) Testing | Vitest (Node environment) + @vitest/coverage-v8 | 5.1.x | Unit tests for the Alpine.js component logic, written as plain JS functions in `static/js/` | Gives the browser code its own coverage report (web target ≥ 65%) |
| E2E Testing | @playwright/test | 1.66.x | Main flows in real browsers, own `e2e/` folder, config starts the app | Assignment's permitted `playwright` part |
| Linting (Python) | Ruff (lint + format), complexity rule ≤ 15 | current | Style, errors, complexity | NFR13 |
| Linting (templates) | djLint | current | Template formatting and lint | Keeps templates consistent |
| Linting (JS) | ESLint | current | Alpine component code | NFR13 |
| Build Tool | pip, npm, Make | — | `make install`, `make test` run everything | Checker runs these |
| Bundler | None | — | — | No build step for Alpine.js |
| Containers | Docker Compose v2 | — | `docker compose up` starts database and app | Assignment's one-command start |
| CI/CD | None | — | — | Local run only (team practice) |
| Monitoring | None | — | — | Local run only |
| Web server | Gunicorn | 27.0.x | Serves Django in the container | Standard WSGI server; approved 2026-12-11 |
| Static files | WhiteNoise | 6.12.x | Serves CSS, JS and fonts with `DEBUG=false` | No extra container; approved 2026-12-11 |
| Logging | Python logging to stderr, structured | — | Errors and events without personal data | NFR6 |

Database choice reason (the assignment asks for it in the SRS): PostgreSQL enforces the hardest rules itself — no overlapping interviews (an exclusion constraint on time ranges), one application per lower-cased email per job (a unique constraint on an expression), one open offer per application (a conditional unique constraint) — and offers row locks for the offer limit and pipeline moves, so these rules hold when two requests arrive at the same moment. Django declares all of these on the models.

### Assignment Compatibility Check

| Assignment rule | How this stack meets it | Status |
|---|---|---|
| Permitted stack names | `python` (django) for the app part; `playwright` for `e2e` | ✅ |
| Back end exposes a REST API and commits its OpenAPI file | DRF under `/api/`; `openapi.yaml` generated by drf-spectacular, committed at most four folders deep, a test fails if it drifts | ✅ |
| Public job pages and one recruiter screen | Django Templates + Alpine.js | ✅ |
| 422 naming bad fields, 401/403/404/409, never a stack trace | Custom DRF exception handler; `DEBUG=False` outside development | ✅ (one small handler) |
| Migrations and invented seed data | Django migrations + a seed management command run at start | ✅ |
| One-command start | `docker compose up` (app runs migrate and seed on start) | ✅ |
| `.env.example`, no secrets; `.dockerignore` beside each Dockerfile | Settings from environment variables | ✅ |
| Hashed passwords, roles, every route checked on the server, others' records 404 | Django auth + DRF permissions + querysets limited to the caller | ✅ |
| Paged, filterable lists | DRF pagination + django-filter; template lists use the same | ✅ |
| UTC storage, Dhaka display | `USE_TZ=True`, `TIME_ZONE="Asia/Dhaka"` for display and date judgements | ✅ |
| Bangla from saving to printing | UTF-8 throughout; Bangla-capable font; printable offer letter page | ✅ |
| Unit tests away from DB and network | Pure rule functions tested with plain pytest | ✅ |
| API tests: good and bad input, status and body | pytest + DRF test client | ✅ |
| UI tests in their own folder, config starts the app | `e2e/` Playwright with `webServer` starting the app | ✅ |
| One command runs every test | Root `Makefile`: `make install`, `make test` (pytest, Vitest, Playwright) | ✅ |
| **Coverage report for each part** | Option (a), approved: app part — pytest-cov HTML/XML (Python + templates), floor ≥ 80%, plus Vitest V8 coverage for the browser JS, floor ≥ 65%; `e2e` part — Playwright HTML test report | ✅ |
| Linter reports no errors, no rule disabled | Ruff, djLint, ESLint | ✅ |
| No packages with known high or critical vulnerabilities; lock files committed | `pip-audit` and `npm audit`; pinned requirements and `package-lock.json`; vendored Alpine.js version recorded | ✅ |
| Screens for the job: real labels, phone-readable, keyboard-usable | Server-rendered HTML forms work with the keyboard by default | ✅ |

### Dependency Compatibility Check (2026-12-11, PyPI and npm registries)

| Package | Version checked | Supports | Result |
|---|---|---|---|
| Django | 5.2.20 (latest 5.2 LTS); 6.1.4 is newest overall | Python 3.13 | ✅ 5.2 chosen |
| djangorestframework | 3.18.3 | Django 5.2–6.1, Python 3.10+ | ✅ |
| drf-spectacular | 0.30.0 | Django up to 6.0 | ✅ with 5.2 (❌ with 6.1) |
| django-filter | 26.2 | Django 5.2–6.1 | ✅ |
| pytest-django | 4.14.0 | Django 5.2–6.0 | ✅ with 5.2 |
| pytest-cov | 7.1.0 | Python 3.13 | ✅ |
| django-coverage-plugin | 3.2.2 | Django 5.2–6.0 | ✅ with 5.2 |
| psycopg (3) | 3.3.10 | Python 3.13, PostgreSQL 17 | ✅ |
| ruff / djlint / pip-audit | 0.17.7 / 1.54.8 / 2.10.1 | Python 3.13 | ✅ |
| python-magic | 0.4.27 (2022), needs system libmagic | — | ❌ dropped: old, adds a system library, and only reads the header |
| pypdf | 7.3.1, stable | Python 3.10+ (3.13 listed) | ✅ parses the PDF to prove it is genuine |
| python-docx | 1.2.0, stable | Python 3.9+ | ✅ opens the DOCX to prove it is genuine |
| @alpinejs/csp | 3.17.6 | browser, vendored; works without `unsafe-eval` | ✅ (replaces the standard build so the CSP holds) |
| @playwright/test | 1.66.0 | Node ≥ 20 | ✅ |
| vitest + @vitest/coverage-v8 | 5.1.2 | Node ^22.12 or ^24 | ✅ (local Node 24.10.0) |
| jsdom | 31.2.0 | Node ^24.15.0 | ❌ dropped: local Node is 24.10.0. Alpine logic is written as plain functions tested in Vitest's Node environment; DOM behaviour is covered by Playwright. Upgrading Node to 24.15+ would allow jsdom later |
| eslint | 10.16.0 | Node ≥ 24 | ✅ |
| gunicorn | 27.0.1 | Python 3.10+ (3.13 listed) | ✅ approved 2026-12-11 |
| whitenoise | 6.12.0 | Django 4.2–6.0, Python 3.10+ (3.13 listed) | ✅ approved 2026-12-11 |
| postgres image | 17 | — | ✅ available locally |

Conclusion: Django 5.2 LTS on Python 3.13 is the newest combination every chosen package supports. Django 6.1 is not used because drf-spectacular, pytest-django and django-coverage-plugin do not yet support it. `pip-audit` and `npm audit` run once the lock files exist.

### Effect on Approved Documents

- NFR12 ("web ≥ 65%") is met by the Alpine.js component code measured with Vitest; templates are measured with the Python coverage. No requirement changes.
- PRD "Repository Structure", "Service Architecture", "Testing Requirements" and the Architect prompt, and the SRS High Level Architecture, were updated on 2026-12-11 to one Django app folder `app/` plus `e2e/`, with pages and API in the same app.

### CV Content Validation (FR3.3, FR3.4; approved 2026-12-11)

A file passes only when it really opens as the type it claims to be. Its name, extension and the browser's declared type are ignored. Every step runs on the server, in order, and the first failure answers 422 naming `cv`:

1. **Size:** 1 byte to 5 × 1024 × 1024 bytes inclusive, checked before anything is parsed.
2. **Signature picks the type:** a file starting with `%PDF-` is treated as a PDF; a file starting with `PK\x03\x04` is treated as a DOCX; anything else is refused.
3. **PDF is parsed:** `pypdf.PdfReader` must open the file without error and find at least one page. An encrypted PDF that cannot be read without a password is refused, because recruiters could not read it.
4. **DOCX is parsed:**
   - `zipfile` must open it as a valid ZIP.
   - The ZIP must hold `[Content_Types].xml` and `word/document.xml`, and the content types must declare the main part as a Word document (`application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml`). This refuses other Office files such as XLSX, and macro-enabled files.
   - The total uncompressed size must be at most 50 MB, so a "ZIP bomb" is refused before it is unpacked.
   - `python-docx` must then open the document without error.
5. **Storage:** only after every check passes is the file saved, under a generated name in the private media folder; the original name is kept as data only.

Why this approach: it is simple (two well-known, stable libraries and the standard `zipfile` module, no system library) and reliable (it proves the file opens, which a header or extension check cannot). The checks are one pure function, `validate_cv(bytes) -> "pdf" | "docx"`, which is unit-tested with real fixtures: a valid PDF, a valid DOCX, an image renamed to `.pdf`, a text file starting with `%PDF-`, a truncated PDF, an XLSX renamed to `.docx`, a ZIP without `word/document.xml`, an empty file, a file of exactly 5 MB, and one of 5 MB + 1 byte.

## Data Models

Conceptual models shared by the API, the pages and the tests. Each is one Django model in the `app/` part. Times are stored in UTC (`USE_TZ=True`). Dates that people judge (deadline, expiry) are calendar dates read in Dhaka time. Field names follow Python conventions. The database rules that keep these models correct when two requests arrive together are listed under each model and defined in Database Schema.

```mermaid
erDiagram
  USER ||--o{ INTERVIEW : "conducts (interviewer)"
  USER ||--o{ PIPELINE_EVENT : "makes (recruiter)"
  USER ||--o{ AUDIT_ENTRY : "acts"
  JOB ||--o{ APPLICATION : receives
  APPLICATION ||--o{ PIPELINE_EVENT : "has history"
  APPLICATION ||--o{ INTERVIEW : has
  APPLICATION ||--o{ OFFER : has
  CLAUSE ||--o{ OFFER_CLAUSE : "used in"
  OFFER ||--o{ OFFER_CLAUSE : contains
```

Text fallback: a Job receives many Applications. Each Application has a pipeline history (PipelineEvent), Interviews and Offers. An Interview is conducted by one interviewer User. An Offer contains OfferClauses, each copied from a Clause in the catalogue. Every important change writes an AuditEntry naming the User who made it.

### User

**Purpose:** a staff member who signs in: a recruiter or an interviewer (FR7.1). Job seekers have no account.

**Key attributes:**
- `email`: string, unique (lower-cased) — sign-in name
- `password`: Django hashed password — never stored or logged in plain text
- `full_name`: string (Bangla or English)
- `role`: enum `recruiter | interviewer` — the only two roles (Q1)
- `is_active`: bool — Django's sign-in switch

**Relationships:** an interviewer conducts many Interviews; a recruiter makes PipelineEvents, Offers and AuditEntries.

**Design note:** Django's built-in user model is extended with `role` through a custom user model set from the first migration, because changing the user model later is hard in Django. Roles are a field, not Django groups, because there are exactly two and they never combine.

### Job

**Purpose:** a job post (FR1, FR2).

**Key attributes:**
- `title`, `description`, `department`, `location`: strings (Bangla or English)
- `employment_type`: enum `permanent | contract` — the two types in the brief; no others (approved decision)
- `salary_min`, `salary_max`: integers in BDT, `salary_min ≤ salary_max`
- `openings`: integer ≥ 1
- `deadline`: date (Dhaka calendar date D)
- `status`: enum `draft | published | closed` — stored state set by the recruiter or by closing
- `published_at`: UTC timestamp, null until published — default sort key (FR2.1)
- `created_at`, `updated_at`: UTC timestamps

**Derived (not stored):** `is_open` = status is `published`, now < 18:00 UTC on D (00:00 Dhaka on D+1), and hired < openings. It is computed on every read and every apply (FR1.2–FR1.4), so no background job is needed. `reserved` = Sent + Accepted offers whose applicant is not yet Hired; `hired` = applications at step Hired.

**Rules in the database:** check `openings ≥ 1`; check `salary_min ≤ salary_max`.

**Rule in the service (capacity):** editing `openings` (PATCH or reopen) takes the job row lock and refuses a value below hired + reserved (Sent offers not past their cutoff, plus Accepted offers whose applicant is not yet Hired) with 422 naming `openings`, so an edit can never break the offer capacity rule (FR6.6).

**Relationships:** has many Applications.

### Application

**Purpose:** one person's application to one job, and where it is in the pipeline (FR3, FR4).

**Key attributes:**
- `job`: Job
- `full_name`: string (Bangla or English)
- `email`: string as entered; `email_key`: trimmed, lower-cased copy used for the one-per-job rule (FR3.2)
- `cv_file`: path in the private media folder (outside the web root); `cv_original_name`, `cv_size`, `cv_type` (`pdf | docx`, from the file signature)
- `snapshot_salary_min`, `snapshot_salary_max`, `snapshot_employment_type`: copied from the Job when the application is made (FR3.6)
- `step`: enum `applied | screening | interview | offer | hired | rejected | withdrawn` (FR4.1)
- `rejected_from`: step enum, null unless the step is Rejected — the step "undo rejection" returns to (FR4.2)
- `version`: integer, raised on every move — detects stale moves (FR4.8)
- `created_at`, `updated_at`: UTC timestamps

**Rules in the database:** unique (`job`, `email_key`) — a second application answers 409, including after Rejected or Withdrawn.

**Relationships:** belongs to one Job; has many PipelineEvents, Interviews and Offers.

### PipelineEvent

**Purpose:** the history of every move, readable and never edited or deleted (FR4.7).

**Key attributes:**
- `application`: Application
- `from_step`, `to_step`: step enum values
- `reason`: text, optional
- `actor`: User (recruiter)
- `created_at`: UTC timestamp

**Design note:** no update or delete path exists in the API or the pages; the model refuses `save()` on an existing row and refuses `delete()`.

### Interview

**Purpose:** one scheduled interview for an application, with one interviewer (FR5).

**Key attributes:**
- `application`: Application (at step Interview when scheduled)
- `interviewer`: User with role `interviewer`
- `starts_at`, `ends_at`: UTC timestamps, entered in Dhaka time; `ends_at > starts_at`
- `status`: enum `scheduled | completed | cancelled`
- `note`: short text, written by the interviewer when completing
- `cancel_reason`: text, optional (approved: cancellation reasons are optional)
- `completed_at`, `cancelled_at`: UTC timestamps, null until then

**Rules in the database:** check `ends_at > starts_at`. Two exclusion constraints on the half-open range `[starts_at, ends_at)`, only for `status = scheduled` or `completed`: no overlap for the same `interviewer`, and no overlap for the same applicant. The applicant is identified by the application's `email_key`, copied onto the interview as `applicant_key`, because the same person may apply to several jobs and must not be in two interviews at once. Cancelled interviews do not block slots (FR5.4).

**Not in the database:** the Friday/Saturday rule (FR5.3) is checked in the service layer in Dhaka time, because it is a calendar rule, not a data-integrity rule.

### Offer

**Purpose:** an offer letter for an application (FR6).

**Key attributes:**
- `application`: Application (at step Offer when created)
- `salary`: integer in BDT; `employment_type`: enum — taken from the Job's current values when the offer is created (FR6.2)
- `snapshot_differs`: bool — set when the Job's current values differ from the application's snapshot, so the warning is shown before sending (FR6.3)
- `status`: enum `draft | sent | accepted | declined | expired | withdrawn` (FR6.4)
- `expires_on`: date (Dhaka); cannot be before today when sent
- `sent_at`, `responded_at`, `withdrawn_at`: UTC timestamps, null until then
- `created_by`: User (recruiter)

**Derived:** a Sent offer reads as Expired from 18:00 UTC on `expires_on` (00:00 Dhaka the next day), checked on every read, on accept and whenever openings are counted (FR6.5). Accepted offers do not expire (approved decision).

**Rules in the database:** at most one open offer per application — unique `application` where `status in (draft, sent, accepted)` (FR6.7). The opening limit (FR6.6) spans several rows, so it is enforced in the service layer under a row lock on the Job (see Core Workflows).

### Clause

**Purpose:** the minimal seeded clause catalogue (FR6.1).

**Key attributes:**
- `group`: enum `common | permanent | contract` — the only condition is the employment type
- `title`, `body`: text (Bangla or English)
- `position`: integer — print order

### OfferClause

**Purpose:** the clause text as it was put into one offer, so editing the catalogue later never changes a letter already made.

**Key attributes:**
- `offer`: Offer; `clause`: Clause (for reference)
- `title`, `body`: copied text; `position`: integer

### AuditEntry

**Purpose:** the audit trail for actions other than pipeline moves: publishing and reopening jobs, scheduling, rescheduling, completing and cancelling interviews, creating, sending, responding to and withdrawing offers, and automatic withdrawals and cancellations (FR4.6, FR4.10, FR4.11).

**Key attributes:**
- `actor`: User, null for automatic changes made by the system on behalf of a move (the move's actor is then recorded in `details`)
- `action`: string, for example `offer.withdrawn`
- `target_type`, `target_id`: what was changed
- `details`: JSON — field changes only; never passwords, tokens, CV contents or personal data beyond ids (NFR6)
- `created_at`: UTC timestamp

**Design note:** append-only, like PipelineEvent.

### Rationale

- **Trade-off: separate PipelineEvent and AuditEntry versus one log.** Pipeline history is shown to recruiters per applicant and must be queried by step, so it gets its own typed table. Other actions vary in shape, so they share one log with JSON details.
- **Snapshot fields on Application and copied clause text on OfferClause** keep old records true when a job or the catalogue changes (FR1.6, Q5).
- **`email_key` copied onto Interview** lets PostgreSQL stop clashes for the same person across jobs without a join, which exclusion constraints cannot use.
- **Derived open/expired states instead of stored ones** follow FR1.4 and FR6.5: the answer is always correct at the moment of the request, with no scheduler.
- **Confirmed by the person (2026-12-11):** "the same applicant" for interview clashes means the same normalised email (`email_key`: trimmed, lower-cased) across all jobs.

## API Specification

REST over JSON under `/api/v1/`. The committed contract is `app/openapi.yaml`, generated by drf-spectacular from the code; a test regenerates it and fails if the committed file differs (NFR10). This section fixes what that file must say.

### Conventions

- **Auth:** Django session cookie (`POST /api/v1/auth/login`), with the CSRF token in the `X-CSRFToken` header on every write. Public endpoints need no sign-in.
- **CSRF on every write, signed in or not:** DRF's `SessionAuthentication` checks CSRF only for signed-in users, so the two anonymous writes, `POST /auth/login` and `POST /public/jobs/{id}/applications`, are wrapped explicitly with Django's `csrf_protect` (a missing or wrong token answers 403 in the shared error body). Every page that holds a form sets the token cookie with `ensure_csrf_cookie`. API tests post to both endpoints without a token and expect 403.
- **Status codes:** 200 read/update, 201 created, 204 sign-out; 401 not signed in; 403 wrong role; 404 not found *or* outside the caller's scope; 409 conflict (duplicate, clash, stale or disallowed move, wrong state); 422 invalid input (NFR1). Never 400 and never a stack trace. Standard protocol errors keep their standard codes in the same body: 405 (wrong method, with `Allow`), 415 (unsupported content type), 503 (health check only).
- **Error body** (one shape for all errors):

```json
{ "status": 422, "code": "validation_error", "message": "Some fields are invalid.",
  "fields": { "cv": ["The file is not a real PDF or DOCX."] } }
```

  A 409 for a move adds `"current_step"` and `"allowed_moves"` (FR4.3).
- **Paging:** `?page=1&page_size=20` (maximum 100); response `{ "count", "page", "page_size", "results": [...] }`. Invalid values answer 422 (FR2.5).
- **Times:** instants are sent and returned as ISO 8601 UTC (`2026-12-14T04:00:00Z`); the pages show them in Dhaka time. Dates (`deadline`, `expires_on`) are `YYYY-MM-DD` Dhaka calendar dates.
- **Stale writes:** moves send the application's `version`; a different current version answers 409 (FR4.8).

### Endpoints

| Method and path | Who | Purpose | Main errors | FR |
|---|---|---|---|---|
| `GET /health` | anyone | Liveness: 200 `{"status":"ok"}` when the database answers, 503 with the error body when it does not; no other details | 503 | Deployment |
| `POST /auth/login` | anyone | Sign in with email and password | 422, 401 | FR7.1 |
| `POST /auth/logout` | signed in | Sign out (204) | 401 | FR7.1 |
| `GET /auth/me` | signed in | Current user and role | 401 | FR7 |
| `GET /public/jobs` | anyone | Open published jobs; `q`, `department`, `location`, `employment_type`, `salary_min`, `salary_max`, `ordering`, `page`, `page_size` | 422 | FR2.1–FR2.6 |
| `GET /public/jobs/{id}` | anyone | Job detail with `is_open` and why closed | 404 (draft or unknown) | FR2.7 |
| `POST /public/jobs/{id}/applications` | anyone | Apply: multipart `full_name`, `email`, `cv` | 422, 404, 409 (duplicate or job closed) | FR3 |
| `GET /jobs` · `POST /jobs` | recruiter | List all jobs (filters, paging) · create a Draft | 401, 403, 422 | FR1.1 |
| `GET /jobs/{id}` · `PATCH /jobs/{id}` | recruiter | Read · edit (`openings` never below hired + reserved, under the job lock) | 404, 422 incl. `openings` | FR1.1, FR1.6 |
| `POST /jobs/{id}/publish` | recruiter | Draft → Published | 409, 422 | FR1.1 |
| `POST /jobs/{id}/close` | recruiter | Close now | 409 | FR1.1 |
| `POST /jobs/{id}/reopen` | recruiter | Reopen with a new `deadline` | 409, 422 `deadline`/`openings` | FR1.5 |
| `GET /applications` | recruiter | All applicants; `job`, `step`, `ordering`, paging; includes per-step counts and `allowed_moves` | 422 | FR4.9 |
| `GET /applications/{id}` | recruiter | Detail with snapshot, interviews, offers | 404 | FR3.6 |
| `GET /applications/{id}/cv` | recruiter | Download the CV (attachment, never public) | 404 | NFR5 |
| `POST /applications/{id}/moves` | recruiter | Move: `to_step`, `reason`, `version` | 409 (disallowed, stale, no completed interview, no accepted offer), 422 `reason` | FR4.2–FR4.8, FR4.10, FR4.11 |
| `GET /applications/{id}/history` | recruiter | Pipeline events, read only | 404 | FR4.7 |
| `GET /interviews` · `POST /interviews` | recruiter | List · schedule: `application`, `interviewer`, `starts_at`, `ends_at` | 409 (clash, wrong step), 422 (times, weekend) | FR5.1–FR5.3 |
| `PATCH /interviews/{id}` | recruiter | Reschedule (times or interviewer) | 409, 422 | FR5.5 |
| `POST /interviews/{id}/cancel` | recruiter | Cancel with optional `reason` | 409 (not Scheduled) | FR5.4 |
| `GET /my/interviews` · `GET /my/interviews/{id}` | interviewer | Own interviews only | 404 for others' | FR5.6, FR7.3 |
| `POST /my/interviews/{id}/complete` | interviewer | Mark Completed with `note` | 409 (before end, not Scheduled), 404 | FR5.6 |
| `GET /users?role=interviewer` | recruiter | Interviewers to choose from | 403 | FR5.1 |
| `POST /applications/{id}/offers` | recruiter | Create a Draft offer from the job's current values; returns `snapshot_differs` and the differences | 409 (wrong step, open offer exists) | FR6.2, FR6.3, FR6.7 |
| `GET /offers/{id}` · `PATCH /offers/{id}` | recruiter | Read · edit Draft `expires_on` | 404, 409, 422 | FR6.4 |
| `POST /offers/{id}/send` | recruiter | Draft → Sent; reserves an opening | 409 (no opening left, not Draft), 422 `expires_on` | FR6.5, FR6.6 |
| `POST /offers/{id}/response` | recruiter | Record `accepted` or `declined` | 409 (expired, not Sent) | FR6.4, FR6.5 |
| `POST /offers/{id}/withdraw` | recruiter | Withdraw; releases the opening | 409 | FR6.4, FR6.6 |
| `GET /offers/{id}/letter` | recruiter | Letter data (clauses in order) for the printable page | 404 | FR6.8 |
| `GET /clauses` | recruiter | The seeded catalogue (read only) | 403 | FR6.1 |

Paths are relative to `/api/v1`. Each endpoint gets at least one API test with good input and one with bad input, checking status and body (team practice).

### Pages (not part of the API)

Rendered by Django Templates; they read through the same service layer and send every write to the API above: `/` and `/jobs/{id}` (public list, detail, apply form), `/login`, `/recruiter/` (one screen with panels: applicants, jobs, interviews, offers), `/recruiter/offers/{id}/letter` (printable), `/my/interviews`. Signed-out access to a staff page redirects to `/login`; the API answers 401 instead.

### Rationale

- **Action endpoints (`/publish`, `/moves`, `/send`) instead of free `PATCH` of `status` or `step`:** each state change has its own rules, error codes and audit entry, so one endpoint per action keeps them testable and stops a client skipping a rule.
- **`/public/...` and `/my/...` prefixes** make the scope visible in the URL and let each prefix use one permission class.
- **Versioned path `/v1`:** costs nothing now and keeps the contract stable.
- **422 instead of DRF's default 400:** required by the assignment; done once in the custom exception handler.

## Components

All components live in the one Django project under `app/`, split into Django apps by business area. Each Django app has the same inner layers: **views** (pages and DRF views: HTTP only), **services** (business rules and transactions), **rules** (pure functions, no database, unit-tested) and **models**. Views never write to models directly; they call a service.

### accounts

**Responsibility:** sign-in, sign-out, the custom user model with `role`, and the permission classes `IsRecruiter` and `IsInterviewer`.
**Key interfaces:** `/api/v1/auth/*`, `/api/v1/users`, `/login` page.
**Dependencies:** Django auth and sessions.

### jobs

**Responsibility:** create, edit, publish, close and reopen jobs; the public list and detail with search and filters; the "is this job open now" answer.
**Key interfaces:** `/api/v1/jobs/*`, `/api/v1/public/jobs*`, public pages `/` and `/jobs/{id}`; service `JobService`; rule `job_is_open(job, now, hired) -> bool` and `deadline_cutoff_utc(date) -> datetime`.
**Dependencies:** `core` (time), `audit`.

### applications

**Responsibility:** applying (CV validation and storage, email normalisation, snapshot), the pipeline and its moves with their side effects (withdraw the open offer, cancel Scheduled interviews), history, and the CV download.
**Key interfaces:** `/api/v1/public/jobs/{id}/applications`, `/api/v1/applications/*`; services `ApplyService`, `PipelineService`; rules `allowed_moves(step, rejected_from) -> set`, `normalise_email(str) -> str`, `validate_cv(bytes) -> "pdf" | "docx"`.
**Dependencies:** `jobs` (is open), `interviews` (cancel, has a completed interview), `offers` (withdraw open offer, offer accepted), `audit`.

### interviews

**Responsibility:** schedule, reschedule, cancel and complete interviews; clash and weekend checks; the interviewer's own list.
**Key interfaces:** `/api/v1/interviews/*`, `/api/v1/my/interviews/*`, page `/my/interviews`; service `InterviewService`; rules `touches_weekend(start, end) -> bool` (Dhaka time), `overlaps(a, b) -> bool` (half-open).
**Dependencies:** `applications` (step must be Interview), `core`, `audit`; the database exclusion constraints are the final clash guard.

### offers

**Responsibility:** create, send, respond to and withdraw offers; the opening limit; expiry; building the letter from clauses.
**Key interfaces:** `/api/v1/applications/{id}/offers`, `/api/v1/offers/*`, `/api/v1/clauses`, page `/recruiter/offers/{id}/letter`; service `OfferService`; rules `offer_is_expired(offer, now) -> bool`, `clauses_for(employment_type) -> list`, `openings_left(openings, hired, reserved) -> int`.
**Dependencies:** `jobs` (row lock for the opening limit), `applications`, `audit`.

### audit

**Responsibility:** the append-only AuditEntry log; one function `record(actor, action, target, details)` that strips personal data from `details`.
**Dependencies:** none (others depend on it).

### core

**Responsibility:** shared pieces with no business rules: Dhaka/UTC conversion (`now_utc()`, `to_dhaka()`, `dhaka_date()`), the 422 exception handler and error body, pagination, the base page template and CSS, and the `seed` management command.
**Dependencies:** none.

### recruiter (pages only)

**Responsibility:** the one recruiter screen with its panels (applicants, jobs, interviews, offers). It renders templates from the services above and holds no rules of its own.
**Dependencies:** `jobs`, `applications`, `interviews`, `offers`.

### Browser code (`app/static/js/`)

**Responsibility:** Alpine.js components (`applyForm`, `moveDialog`, `scheduleForm`, `offerForm`, `apiClient`). Their logic is written as plain functions (CV pre-check, building requests, mapping 422 fields to inputs) so Vitest can test it without a browser.
**Dependencies:** the API only; Alpine.js vendored in `static/vendor/`.

### Component Diagram

```mermaid
graph LR
  JSC[static/js Alpine components] -- JSON /api/v1 --> VIEWS
  subgraph DjangoApp["app/ (Django)"]
    VIEWS[Views: pages and DRF] --> ACC[accounts]
    VIEWS --> JOBS[jobs]
    VIEWS --> APPS[applications]
    VIEWS --> INT[interviews]
    VIEWS --> OFF[offers]
    REC[recruiter pages] --> JOBS & APPS & INT & OFF
    APPS --> JOBS
    APPS --> INT
    APPS --> OFF
    INT --> APPS
    OFF --> JOBS
    JOBS & APPS & INT & OFF --> AUD[audit]
    JOBS & APPS & INT & OFF --> CORE[core]
  end
  JOBS & APPS & INT & OFF & AUD --> DB[(PostgreSQL)]
  APPS --> FS[[Private CV storage]]
```

Text fallback: the Alpine components call the DRF views over JSON. Views call the business-area services: accounts, jobs, applications, interviews, offers; the recruiter pages read from jobs, applications, interviews and offers. Applications calls jobs (is it open), interviews (cancel, completed check) and offers (withdraw, accepted check); interviews checks the application's step; offers locks the job row for the opening limit. All business areas write to audit and use core, store data in PostgreSQL, and applications stores CVs in private storage.

### Rationale

- **Django apps by business area**, not by layer, so each FR group has one home and its tests sit beside it.
- **Pure `rules` modules** hold every date, step and limit decision, so the team practice "unit tests away from the database and network" is met directly.
- **applications ↔ interviews/offers depend on each other** only through service calls inside one transaction (a move and its side effects commit or fail together); no circular imports at module level — services are imported inside functions where needed.

## Core Workflows

Each workflow runs in one database transaction (`transaction.atomic`). Where two requests could race, the order of the steps below is what keeps the result the same as one request after the other.

### 1. Apply to a job (FR1.2–FR1.4, FR3)

```mermaid
sequenceDiagram
  actor S as Job seeker
  participant A as Alpine applyForm
  participant V as API view
  participant AS as ApplyService
  participant DB as PostgreSQL
  S->>A: fill form, choose CV
  A->>A: pre-check type and size (keeps answers)
  A->>V: POST /public/jobs/{id}/applications (multipart)
  V->>AS: apply(job_id, name, email, cv)
  AS->>AS: validate fields, validate_cv(bytes)
  AS->>AS: write CV to private storage under a generated name
  AS->>DB: SELECT job FOR SHARE
  AS->>AS: job_is_open(job, now_utc, hired)?
  AS->>DB: INSERT application (email_key, snapshot, step=applied)
  alt unique (job, email_key) violated
    DB-->>AS: IntegrityError
    AS-->>V: 409 duplicate
  else ok
    AS-->>V: 201 application
  end
  V-->>A: JSON
  A-->>S: success, or field errors next to the fields
```

Text fallback: the browser pre-checks the CV and posts the form. The service validates every field and the CV content, locks the job for share, checks it is open at the server's current time, and inserts the application. The unique index on (job, email_key) settles two simultaneous applications: one wins, the other gets 409. The CV is written under a generated name before the transaction starts; if anything after that fails (closed job, duplicate, database error), the service deletes the file before re-raising, so a refused application leaves no file and a saved application never points to a missing file. A file left behind by a crash between the two steps is never referenced and never served. Closed job answers 409; bad fields 422.

### 2. Move an applicant (FR4.2–FR4.8, FR4.10, FR4.11)

```mermaid
sequenceDiagram
  actor R as Recruiter
  participant V as API view
  participant PS as PipelineService
  participant DB as PostgreSQL
  R->>V: POST /applications/{id}/moves {to_step, reason, version}
  V->>PS: move(...)
  PS->>DB: SELECT job FOR UPDATE, then application FOR UPDATE
  alt version differs
    PS-->>V: 409 stale (current_step, allowed_moves)
  else
    PS->>PS: to_step in allowed_moves(step, rejected_from)? reason given?
    PS->>PS: guards: Interview→Offer needs a completed interview; Offer→Hired needs an accepted offer
    opt leaving Interview
      PS->>DB: cancel Scheduled interviews + audit
    end
    opt to Rejected/Withdrawn, or Offer→Interview
      PS->>DB: withdraw open offer (releases opening) + audit
    end
    PS->>DB: UPDATE step, rejected_from, version+1
    PS->>DB: INSERT pipeline_event
    PS-->>V: 200 application
  end
```

Text fallback: the service locks the job row and then the application row (the lock order below), then compares the client's `version`; a second simultaneous move waits for the lock, sees the raised version and gets 409. It checks the move is allowed and its guards hold, applies the side effects (cancel Scheduled interviews when leaving Interview; withdraw the open offer on Rejected, Withdrawn or Offer→Interview), updates the step and writes the pipeline event, all in one transaction.

### 3. Schedule or reschedule an interview (FR5.1–FR5.5)

Text-only workflow (no diagram needed): the service locks the application row and checks its step is Interview and the interviewer has the interviewer role; converts the Dhaka inputs to UTC; checks end > start and `touches_weekend` (422 naming the time field); then inserts or updates the interview. The two exclusion constraints (interviewer, applicant email key) are the final judge: if two schedules race for the same slot, one commits and the other's `IntegrityError` becomes 409 naming the clash. A reschedule updates the same row, so its old slot never clashes with itself; if it fails, the transaction rolls back and the old times remain.

### 4. Send an offer within the openings (FR6.5–FR6.7)

```mermaid
sequenceDiagram
  actor R as Recruiter
  participant V as API view
  participant OS as OfferService
  participant DB as PostgreSQL
  R->>V: POST /offers/{id}/send
  V->>OS: send(offer_id)
  OS->>DB: SELECT job FOR UPDATE (via offer → application → job)
  OS->>DB: SELECT offer FOR UPDATE
  OS->>OS: status is draft? expires_on ≥ today (Dhaka)?
  OS->>DB: mark Sent offers past their cutoff as expired
  OS->>DB: count hired + sent (not past cutoff) + accepted (not hired)
  alt openings_left = 0
    OS-->>V: 409 no opening left
  else
    OS->>DB: UPDATE offer status=sent, sent_at
    OS->>DB: INSERT audit
    OS-->>V: 200 offer
  end
```

Text fallback: sending locks the job row first, so every action that reserves or uses an opening for that job (send, accept, move to Hired) runs one at a time. It then marks this job's Sent offers that are past their cutoff as `expired` (they no longer reserve an opening), checks the offer is a Draft with a valid expiry, counts hired plus reserved, and sends only if an opening is left; otherwise 409. Accepting rechecks expiry (an expired offer answers 409). Moving Offer→Hired takes the same job lock and does not count the accepted offer twice. Every count of reserved openings excludes Sent offers past their cutoff, even before they are marked, so an expired offer releases its opening at 00:00 Dhaka without any background job. Decline and withdraw take the same job lock for consistency.

### 5. Interviewer completes an interview (FR5.6, FR7.3)

Text-only workflow: the query is limited to `interviewer = request.user`, so another interviewer's id answers 404. The service locks the row, requires status Scheduled and now ≥ `ends_at` (409 otherwise), saves the note and `completed_at`, and writes an audit entry. No pipeline move happens.

### 6. Edit a job's openings (FR6.6)

Text-only workflow: editing `openings` (PATCH or reopen) locks the job row, the same lock that send, accept and hire take, then counts hired plus reserved (excluding Sent offers past their cutoff) and refuses a lower value with 422 naming `openings`. Because the count and the update happen under one lock, an offer sent at the same moment cannot slip past the new limit. A concurrency test sends an offer and lowers openings at once.

### Lock Order

Always job → application → interview/offer. Every workflow takes locks in this order, so two workflows cannot wait on each other (no deadlock by design). As a safety net, each transaction sets `SET LOCAL lock_timeout = '5s'`; if PostgreSQL still reports a deadlock or the timeout is reached, the transaction rolls back completely (including CV cleanup) and the request answers 409 `try_again`. Nothing is retried automatically, so a request never runs twice. A concurrency test forces each case.

## Database Schema

PostgreSQL 17. The schema is created only by Django migrations; the SQL below is what those migrations must produce (names shortened, Django's own auth/session tables omitted). The ERD is in Data Models. Every constraint here is declared on the Django model (`CheckConstraint`, `UniqueConstraint` with `condition`/expressions, `django.contrib.postgres` `ExclusionConstraint`) so the migration creates it.

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;  -- equality on ids/text inside exclusion constraints

CREATE TABLE accounts_user (
  id            bigserial PRIMARY KEY,
  email         varchar(254) NOT NULL,
  password      varchar(128) NOT NULL,           -- Django hash, never plain text
  full_name     varchar(200) NOT NULL,
  role          varchar(12)  NOT NULL CHECK (role IN ('recruiter','interviewer')),
  is_active     boolean NOT NULL DEFAULT true,
  last_login    timestamptz
);
CREATE UNIQUE INDEX user_email_ci ON accounts_user (lower(email));

CREATE TABLE jobs_job (
  id              bigserial PRIMARY KEY,
  title           varchar(200) NOT NULL,
  description     text NOT NULL,
  department      varchar(100) NOT NULL,
  location        varchar(100) NOT NULL,
  employment_type varchar(10) NOT NULL CHECK (employment_type IN ('permanent','contract')),
  salary_min      integer NOT NULL CHECK (salary_min >= 0),
  salary_max      integer NOT NULL,
  openings        integer NOT NULL CHECK (openings >= 1),
  deadline        date NOT NULL,                   -- Dhaka calendar date
  status          varchar(10) NOT NULL CHECK (status IN ('draft','published','closed')),
  published_at    timestamptz,
  created_at      timestamptz NOT NULL,
  updated_at      timestamptz NOT NULL,
  CHECK (salary_min <= salary_max)
);
CREATE INDEX job_public_list ON jobs_job (status, published_at DESC, id DESC);

CREATE TABLE applications_application (
  id                        bigserial PRIMARY KEY,
  job_id                    bigint NOT NULL REFERENCES jobs_job(id) ON DELETE RESTRICT,
  full_name                 varchar(200) NOT NULL,
  email                     varchar(254) NOT NULL,
  email_key                 varchar(254) NOT NULL,   -- trim + lower, set by the service
  cv_file                   varchar(255) NOT NULL,   -- generated name in private storage
  cv_original_name          varchar(255) NOT NULL,
  cv_size                   integer NOT NULL CHECK (cv_size BETWEEN 1 AND 5242880),
  cv_type                   varchar(4) NOT NULL CHECK (cv_type IN ('pdf','docx')),
  snapshot_salary_min       integer NOT NULL,
  snapshot_salary_max       integer NOT NULL,
  snapshot_employment_type  varchar(10) NOT NULL,
  step          varchar(10) NOT NULL CHECK (step IN
                ('applied','screening','interview','offer','hired','rejected','withdrawn')),
  rejected_from varchar(10) CHECK (rejected_from IN ('applied','screening','interview','offer')),
  version       integer NOT NULL DEFAULT 1,
  created_at    timestamptz NOT NULL,
  updated_at    timestamptz NOT NULL,
  CONSTRAINT one_application_per_person UNIQUE (job_id, email_key),
  CHECK ((step = 'rejected') = (rejected_from IS NOT NULL))
);
CREATE INDEX application_job_step ON applications_application (job_id, step);

CREATE TABLE applications_pipelineevent (
  id             bigserial PRIMARY KEY,
  application_id bigint NOT NULL REFERENCES applications_application(id) ON DELETE RESTRICT,
  from_step      varchar(10) NOT NULL,
  to_step        varchar(10) NOT NULL,
  reason         text NOT NULL DEFAULT '',
  actor_id       bigint NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
  created_at     timestamptz NOT NULL
);
CREATE INDEX pipelineevent_app ON applications_pipelineevent (application_id, created_at);

CREATE TABLE interviews_interview (
  id             bigserial PRIMARY KEY,
  application_id bigint NOT NULL REFERENCES applications_application(id) ON DELETE RESTRICT,
  applicant_key  varchar(254) NOT NULL,           -- copy of the application's email_key
  interviewer_id bigint NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
  starts_at      timestamptz NOT NULL,
  ends_at        timestamptz NOT NULL,
  status         varchar(10) NOT NULL CHECK (status IN ('scheduled','completed','cancelled')),
  note           text NOT NULL DEFAULT '',
  cancel_reason  text NOT NULL DEFAULT '',
  completed_at   timestamptz,
  cancelled_at   timestamptz,
  CHECK (ends_at > starts_at),
  CONSTRAINT no_interviewer_clash EXCLUDE USING gist
    (interviewer_id WITH =, tstzrange(starts_at, ends_at, '[)') WITH &&)
    WHERE (status <> 'cancelled'),
  CONSTRAINT no_applicant_clash EXCLUDE USING gist
    (applicant_key WITH =, tstzrange(starts_at, ends_at, '[)') WITH &&)
    WHERE (status <> 'cancelled')
);
CREATE INDEX interview_interviewer_start ON interviews_interview (interviewer_id, starts_at);

CREATE TABLE offers_clause (
  id        bigserial PRIMARY KEY,
  "group"   varchar(10) NOT NULL CHECK ("group" IN ('common','permanent','contract')),
  title     varchar(200) NOT NULL,
  body      text NOT NULL,
  position  integer NOT NULL
);

CREATE TABLE offers_offer (
  id               bigserial PRIMARY KEY,
  application_id   bigint NOT NULL REFERENCES applications_application(id) ON DELETE RESTRICT,
  salary           integer NOT NULL CHECK (salary >= 0),
  employment_type  varchar(10) NOT NULL CHECK (employment_type IN ('permanent','contract')),
  snapshot_differs boolean NOT NULL,
  status           varchar(10) NOT NULL CHECK (status IN
                   ('draft','sent','accepted','declined','expired','withdrawn')),
  expires_on       date NOT NULL,                  -- Dhaka calendar date
  sent_at          timestamptz,
  responded_at     timestamptz,
  withdrawn_at     timestamptz,
  created_by_id    bigint NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
  created_at       timestamptz NOT NULL
);
CREATE UNIQUE INDEX one_open_offer ON offers_offer (application_id)
  WHERE status IN ('draft','sent','accepted');

CREATE TABLE offers_offerclause (
  id        bigserial PRIMARY KEY,
  offer_id  bigint NOT NULL REFERENCES offers_offer(id) ON DELETE CASCADE,
  clause_id bigint NOT NULL REFERENCES offers_clause(id) ON DELETE RESTRICT,
  title     varchar(200) NOT NULL,
  body      text NOT NULL,
  position  integer NOT NULL
);

CREATE TABLE audit_auditentry (
  id          bigserial PRIMARY KEY,
  actor_id    bigint REFERENCES accounts_user(id) ON DELETE RESTRICT,
  action      varchar(50) NOT NULL,
  target_type varchar(30) NOT NULL,
  target_id   bigint NOT NULL,
  details     jsonb NOT NULL DEFAULT '{}',
  created_at  timestamptz NOT NULL
);
CREATE INDEX audit_target ON audit_auditentry (target_type, target_id, created_at);
```

### Notes

- **Stored "expired":** a Sent offer is expired by time (Core Workflows). Reads show it as Expired from the cutoff without writing; write workflows on that job (send, accept, hire) update it to `expired` under the job lock. Opening counts always exclude Sent offers past their cutoff, so the stored status never affects capacity.
- **Completed interviews keep their slot** (the exclusion constraints skip only `cancelled`), so a finished interview can never be double-booked afterwards by a reschedule.
- **Keyword search** uses `ILIKE` on title and description over Unicode-NFC-normalised text, with the user's input passed as a parameter (never as query syntax, FR2.3). At this data size no full-text index is needed.
- **No deletes in the product:** foreign keys use `RESTRICT`, so history cannot be lost by accident; the only cascade is clause copies with their offer.
- **Seed data** is loaded by the `seed` management command after migrations (FR8.1), never by a migration, so tests start from an empty database. The command is **non-destructive and idempotent**: it never deletes or updates rows, creates each seed record only if its natural key is absent (user email, clause title, job title + department), and skips the whole job/application set when any job already exists. Running it on every start (`SEED_ON_START=true`) therefore never changes data that people have entered.

### Rationale

- **Constraints in the database, not only in code:** the hardest rules (one application per person, no clashes, one open offer) must hold under simultaneous requests; the database is the only place that sees both requests.
- **`btree_gist`** is the standard PostgreSQL extension needed to mix equality (`interviewer_id`, `applicant_key`) with range overlap in one exclusion constraint; Django's `BtreeGistExtension` migration operation installs it.
- **Text enums with CHECK** instead of PostgreSQL enum types: Django handles them with `choices` and they are easy to migrate.

## Frontend Architecture

Server-rendered Django Templates with small Alpine.js components. No SPA, no bundler, no client-side router. The UX Expert's front-end spec, when written, refines the look; this section fixes the structure.

### Template Organisation

```text
app/templates/
  base.html                 # <html lang>, font, CSS, Alpine script, skip link, header, messages
  partials/                 # form_field.html, pagination.html, step_badge.html, empty_state.html
  public/                   # job_list.html, job_detail.html (with apply form)
  accounts/login.html
  recruiter/                # screen.html + panels/applicants.html, jobs.html, interviews.html, offers.html
  recruiter/offer_letter.html   # printable, own print stylesheet
  interviewer/my_interviews.html
  errors/                   # 404.html, 403.html, 500.html (no stack traces)
app/static/
  css/app.css, css/print.css
  vendor/alpine-csp-3.17.6.min.js   # Alpine's CSP build (@alpinejs/csp), vendored, version in the file name
  js/main.js                # registers every component with Alpine.data(); no inline scripts
  js/api.js                 # apiClient: fetch + CSRF + error mapping
  js/apply-form.js, js/move-dialog.js, js/schedule-form.js, js/offer-form.js
  js/*.test.js lives in app/static/js/__tests__/ (Vitest)
```

### Component Pattern

Each Alpine component is a factory whose logic lives in plain exported functions, so Vitest tests the logic without a browser and Playwright tests the page:

```javascript
// js/apply-form.js
export const MAX_CV_BYTES = 5 * 1024 * 1024;

export function precheckCv(file) {
  if (!file || file.size === 0) return "Choose a CV file.";
  if (file.size > MAX_CV_BYTES) return "The CV must be 5 MB or smaller.";
  if (!/\.(pdf|docx)$/i.test(file.name)) return "The CV must be a PDF or DOCX file.";
  return null; // the server still checks the real content
}

export function applyForm(jobId, api) {
  return {
    errors: {}, sending: false,
    async submit(event) {           // referenced by name: x-on:submit.prevent="submit"
      const form = event.target;
      const cvError = precheckCv(form.cv.files[0]);
      if (cvError) { this.errors = { cv: [cvError] }; return; }
      this.sending = true;
      const result = await api.postForm(`/api/v1/public/jobs/${jobId}/applications`, new FormData(form));
      this.sending = false;
      this.errors = result.ok ? {} : result.fields;   // the form's inputs are never cleared on error
      if (result.ok) window.location.assign(`/jobs/${jobId}?applied=1`);
    },
  };
}
```

Components are registered in `static/js/main.js` with `Alpine.data(...)`; `base.html` loads it as a same-origin file, never as an inline script. The project uses **Alpine's CSP build** (`@alpinejs/csp` 3.17.6), because the standard build evaluates attribute expressions with `new Function`, which the Content-Security-Policy (no `unsafe-eval`) would block. With the CSP build, template attributes hold only property paths and methods referenced by name (`x-on:submit.prevent="submit"`, `x-text="cvError"`), and the CSP build's supported expressions are re-checked against its documentation before code generation; all logic stays in the registered components. No global store.

### State Management

- **Public search:** a plain GET form; filters, sort and page are the URL (FR2.6). Works without JavaScript.
- **Recruiter screen:** the selected panel and filters are query parameters (`?panel=applicants&job=3&step=offer`), so reloads keep the view. Each panel is a normal page section; actions open an Alpine dialog, call the API, and on success reload the panel's section.
- **Form state:** local to each component (`errors`, `sending`); inputs keep their values on error because the page is not reloaded.

### Routing

Django URL routes, no client router:

| Path | View | Access |
|---|---|---|
| `/` | public job list | anyone |
| `/jobs/<id>` | job detail + apply form | anyone (draft → 404) |
| `/login`, `/logout` | sign-in page, sign-out | anyone / signed in |
| `/recruiter/` | the recruiter screen with panels | recruiter (else 403; signed out → redirect to `/login`) |
| `/recruiter/offers/<id>/letter` | printable offer letter | recruiter |
| `/my/interviews` | interviewer's own interviews | interviewer |

### API Client (`js/api.js`)

One `apiClient` used by every component: reads the CSRF token from the cookie, sends `X-CSRFToken`, `credentials: "same-origin"`, and turns every response into `{ ok, status, data, fields, message }`. A 401 sends the user to `/login?next=...`; a 409 shows its message (and allowed moves) in the dialog; 422 fields are mapped to inputs by name.

### Accessibility, Language and Style (assignment rules, no WCAG target)

- Real `<label>` for every input; errors linked with `aria-describedby`; focus moves to the first error.
- Keyboard: every action is a `<button>` or link; dialogs trap focus and close with Escape.
- Phone-readable: one-column layout under 640 px; tables become stacked rows.
- Bangla: UTF-8, `lang` set on Bangla content, a Bangla-capable font (Noto Sans Bengali, served locally) in both screen and print CSS.
- One stylesheet with CSS variables; no gradients, no emoji as icons, no filler text.

### Rationale

- **Logic in plain functions** meets the 65% JS coverage floor with fast tests and no jsdom (dropped for the Node version).
- **Reload a panel section after a write** instead of keeping a client copy of the data: the server stays the single source of truth and the templates stay the only renderer.
- **Vendored Alpine.js** keeps the app offline-capable and its version pinned in the file name.

## Backend Architecture

### Project Layout (per Django app)

```text
app/
  manage.py
  config/                 # settings.py (env vars only), urls.py, wsgi.py
  core/                   # time.py, errors.py (exception handler), pagination.py, management/commands/seed.py
  accounts/  jobs/  applications/  interviews/  offers/  audit/  recruiter/
    models.py             # data + database constraints
    rules.py              # pure functions: no ORM, no network, no clock (time is passed in)
    services.py           # transactions, locks, calls rules, writes audit
    serializers.py        # DRF input/output shapes and field validation
    api.py                # DRF views (thin: permission → serializer → service → response)
    views.py              # template views (thin: read via services, render)
    urls.py
    tests/                # unit (rules), api, scenario (acceptance criteria), concurrency
```

### Thin View, Service, Rule

```python
# applications/api.py
class MoveView(APIView):
    permission_classes = [IsRecruiter]

    def post(self, request, pk):
        data = MoveSerializer(data=request.data)
        data.is_valid(raise_exception=True)          # → 422 via the exception handler
        application = PipelineService.move(
            application_id=pk, actor=request.user, now=now_utc(), **data.validated_data
        )
        return Response(ApplicationSerializer(application).data)

# applications/rules.py — no database, unit-tested
MAIN_PATH = ["applied", "screening", "interview", "offer", "hired"]
ACTIVE = {"applied", "screening", "interview", "offer"}

def allowed_moves(step: str, rejected_from: str | None) -> set[str]:
    if step == "rejected":
        return {rejected_from} if rejected_from else set()
    if step not in ACTIVE:
        return set()                                 # hired and withdrawn are final
    i = MAIN_PATH.index(step)
    moves = {"rejected", "withdrawn", MAIN_PATH[i + 1]}
    if i > 0:
        moves.add(MAIN_PATH[i - 1])
    return moves
```

Services raise domain errors (`Conflict`, `NotFound`, `Invalid(field, message)`); the exception handler in `core/errors.py` maps them, DRF validation errors and `IntegrityError` from named constraints (`one_application_per_person`, `no_interviewer_clash`, `no_applicant_clash`, `one_open_offer`) to the one error body: 422 or 409. Anything unexpected is logged and answered with a plain 500 body, never a stack trace.

### Authentication and Authorisation

- Django session sign-in; DRF `SessionAuthentication` (CSRF enforced for signed-in requests); login and public applications are anonymous, so they are explicitly protected with `csrf_protect` (see API Conventions). Passwords use Django's default hasher. Sign-in failures answer 401 with one message for both wrong email and wrong password. Repeated sign-in failures are not rate-limited beyond Django's defaults (not in the brief).
- Permission classes: `IsRecruiter`, `IsInterviewer`; unauthenticated → 401, wrong role → 403 (FR7.2). DRF's own `SessionAuthentication` makes unauthenticated requests answer **403**, because it defines no `WWW-Authenticate` header. The project therefore uses a small subclass, `core.auth.SessionAuth`, whose `authenticate_header()` returns `Session`; DRF then answers 401 for no sign-in and keeps 403 for the wrong role. API tests check both.
- Ownership by queryset: interviewer endpoints start from `Interview.objects.filter(interviewer=request.user)`, so others' records are simply not found → 404 (FR7.3).
- Template views use `LoginRequiredMixin` + a role mixin; signed-out → redirect to `/login`, wrong role → 403 page.

### Time Handling (`core/time.py`)

- `DHAKA = ZoneInfo("Asia/Dhaka")`; `now_utc()` is the only place the clock is read, and services pass `now` into rules, so tests fix time without mocking.
- `deadline_cutoff_utc(d) = datetime.combine(d + 1 day, 00:00, DHAKA).astimezone(UTC)` → 18:00 UTC on D. Same function for offer expiry.
- `touches_weekend(start, end)`: converts to Dhaka and refuses if any part of [start, end) falls on a Friday or Saturday.

### Files

CVs are stored under `PRIVATE_MEDIA_ROOT` (outside `STATIC_ROOT` and not served by any URL except the recruiter-only download view, which streams the file with `Content-Disposition: attachment` and the stored type).

### Configuration

All settings from environment variables, listed in `.env.example`: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` (false by default), `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL` (or `POSTGRES_*`), `PRIVATE_MEDIA_ROOT`, `SEED_ON_START`. No secret has a default value in code; the app refuses to start without `DJANGO_SECRET_KEY`.

### Logging

Python `logging` to stderr in one line per event: level, logger, request id, action, ids. Never passwords, tokens, CV contents, names or emails (NFR6).

### Rationale

- **Rules take `now` as an argument**: deadline and expiry edge cases (23:59:59 vs 00:00 Dhaka) are tested exactly, with no clock mocking.
- **Constraint names mapped to 409** in one place: the database is the final judge, and every race still produces the documented error.
- **Thin views** keep cyclomatic complexity low and put each rule in one tested place (team code style).

## Unified Project Structure

```text
hr-recruitment-module/
├── app/                          # part 1: Django (API + pages), stack "django"
│   ├── Dockerfile
│   ├── .dockerignore             # excludes .git, .env, node_modules, coverage
│   ├── requirements.in           # direct dependencies
│   ├── requirements.txt          # pinned lock file (pip-compile --generate-hashes), committed
│   ├── pyproject.toml            # ruff (incl. C901 max-complexity 15), pytest, coverage, djlint
│   ├── package.json              # vitest, @vitest/coverage-v8, eslint
│   ├── package-lock.json         # committed
│   ├── eslint.config.js, vitest.config.js
│   ├── openapi.yaml              # committed contract (≤ 4 folders deep)
│   ├── manage.py
│   ├── config/  core/  accounts/  jobs/  applications/  interviews/  offers/  audit/  recruiter/
│   ├── templates/
│   ├── static/  (css/, js/, js/__tests__/, vendor/)
│   └── tests/fixtures/cv/        # real and fake CV files for validation tests
├── e2e/                          # part 2: Playwright, stack "playwright"
│   ├── package.json, package-lock.json
│   ├── playwright.config.ts      # webServer starts the app; projects: desktop Chromium, phone
│   └── tests/                    # apply.spec.ts, pipeline.spec.ts, interviews.spec.ts, offers.spec.ts
├── aidlc-docs/                   # committed AI-DLC records and business documents (.md + .xlsx)
├── _bmad/                        # BMAD 4.44.3 framework (committed, required)
├── .bmad-core -> _bmad           # committed relative symlink
├── docker-compose.yml            # services: db (postgres:17), app
├── .env.example                  # every setting, no real secrets
├── Makefile                      # install, test, lint, up, seed
├── SUBMISSION.md                 # parts: { path: app, stack: django }, { path: e2e, stack: playwright }
├── README.md                     # how to run, test and log in with seed users
└── .gitignore                    # .env, AI tool folders, aidlc/, CONTEXT.md, local assignment files
```

### Makefile Targets

| Target | Does |
|---|---|
| `make install` | create `app/.venv`, `pip install -r app/requirements.txt`, `npm ci` in `app/` and `e2e/`, `npx playwright install chromium` |
| `make lint` | `ruff check`, `ruff format --check`, `djlint --check`, `eslint` (zero errors) |
| `make test` | lint, then pytest with coverage (`--cov-fail-under=80`, HTML + XML in `app/coverage/`), Vitest with V8 coverage (threshold 65%, `app/coverage-js/`), Playwright (HTML report in `e2e/playwright-report/`); stops at the first failure |
| `make audit` | `pip-audit -r app/requirements.txt`, `npm audit --audit-level=high` in both parts |
| `make up` | `docker compose up --build` |

### Rationale

- **Two parts, not three:** pages and API are one Django app; `e2e/` is separate because the assignment wants UI tests in their own folder with a config that starts the app.
- **`requirements.txt` with hashes** is the Python lock file the assignment asks to commit; no extra tool (Poetry, uv) to learn.
- **Coverage outputs** (`coverage/`, `coverage-js/`, `playwright-report/`) are generated, not committed (already in `.gitignore` as `coverage/`; the other two are added when the parts are created).

## Development Workflow

### Prerequisites

Docker with Compose v2; for running tests on the host: Python 3.13, Node 24 (24.10 or later), GNU Make. PostgreSQL runs in Docker in every case.

### First Setup

```bash
cp .env.example .env          # then set DJANGO_SECRET_KEY to any long random value
make install                  # Python venv + npm packages + Playwright browser
docker compose up --build     # db + app; the app runs migrate, then seed when SEED_ON_START=true
# open http://localhost:8000  — seed sign-ins are listed in README.md (invented, local only)
```

### Daily Commands

```bash
make up        # start db + app
make lint      # zero errors before every commit
make test      # every test + coverage reports (run before every push)
make audit     # dependency vulnerabilities (high/critical must be zero)
docker compose exec app python manage.py makemigrations   # after a model change
docker compose exec app python manage.py spectacular --file openapi.yaml  # after an API change
```

Tests run against the `db` container (pytest-django creates and drops its own test database). Playwright's `webServer` starts the app with a fresh migrated and seeded test database on its own port.

### Environment Configuration

```bash
# .env.example (committed; .env is never committed)
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
POSTGRES_DB=recruitment
POSTGRES_USER=recruitment
POSTGRES_PASSWORD=change-me
POSTGRES_HOST=db
POSTGRES_PORT=5432
PRIVATE_MEDIA_ROOT=/data/private
SEED_ON_START=true
```

### Per-Unit Cycle (team practice)

1. Write each acceptance criterion and edge case of the Unit as a scenario test named after it (pytest API/service scenarios; Playwright for UI flows).
2. Write the code until those scenarios pass.
3. Write unit tests for the Unit's rules.
4. `make lint` and `make test` pass; regenerate `openapi.yaml` if the API changed.
5. The person reviews every line and commits with a typed message (the AI only proposes it); `main` stays working after each commit.

## Deployment Architecture

The system runs locally only (team practice): there is no hosted environment, no staging or production, and no hosted CI. "Deployment" means starting it with one command on the checker's or the learner's machine.

### Containers

| Service | Image | Port | Notes |
|---|---|---|---|
| `db` | `postgres:17` | 5432 (internal only) | Named volume `pgdata`; health check `pg_isready`; credentials from `.env` |
| `app` | built from `app/Dockerfile` (`python:3.13-slim`) | 8000 → 8000 | Waits for `db` healthy; entrypoint runs `migrate`, then `seed` if `SEED_ON_START=true`, then the server; named volume for private CVs |

The `app` image installs the pinned `requirements.txt`, runs `collectstatic`, runs as a non-root user, and serves with Gunicorn; static files are served by WhiteNoise. Both were approved and checked on 2026-12-11 (gunicorn 27.0.x, whitenoise 6.12.x; see Dependency Compatibility Check).

### Environments

| Environment | How it runs | Purpose |
|---|---|---|
| Development | `docker compose up` (or `manage.py runserver` against the `db` container) | Building and trying the app |
| Test | pytest's own test database; Playwright's `webServer` with a fresh seeded database | `make test` |
| Release check | A fresh clone: `cp .env.example .env`, `make install`, `make test`, `docker compose up` | Proves the last commit on `main` works for the checker |

### Release and Rollback

- The release is the last commit on `main` before the deadline, checked on a fresh clone as above.
- Rollback is reverting to the previous working commit on `main`. Because `main` stays working after every commit, the last good commit is always one step back. Migrations are written so a revert of one Unit does not need data repair.
- **Destructive reset (not a rollback):** `docker compose down -v` deletes the database and CV volumes, losing every record. It is used only to start again from fresh seed data locally, never as a way to undo a change.
- Health check: `GET /api/v1/health` returns 200 when the database answers; Compose uses it for the `app` service.

### Rationale

- **Gunicorn + WhiteNoise instead of `runserver` in the container:** `DEBUG=false` must still serve static files, and the checker sees the app as it would really run; both are small, standard and need no extra container.
- **No reverse proxy (Nginx):** one local user, one port; it would add a container without benefit.

## Security and Performance

### Security

| Area | Measure | Source |
|---|---|---|
| Passwords | Django's default hasher (PBKDF2); never logged or returned | FR7.1 |
| Sessions and CSRF | `SESSION_COOKIE_HTTPONLY`, `SameSite=Lax`, CSRF on every write (pages and API), including the anonymous login and public application endpoints via explicit `csrf_protect`; cookies not marked `Secure` because the app runs on local HTTP, with a comment saying why | FR7 |
| Authorisation | Role permission classes on every staff endpoint and page; ownership by queryset → 404 for others' records; tests for 401/403/404 on every protected endpoint | FR7.2, FR7.3 |
| Input | Every field validated by serializers on the server; the ORM uses parameters only; keyword search never treated as query syntax | NFR1, FR2.3 |
| Output | Django template auto-escaping on; no `|safe` on user text; Alpine uses `x-text`, never `x-html` | — |
| Headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, a Content-Security-Policy allowing only same-origin scripts, styles and fonts, with no `unsafe-inline` scripts and no `unsafe-eval` (hence Alpine's CSP build) | — |
| CV files | Content validated by parsing (see CV Content Validation); size checked from the uploaded file (uploads over Django's 2.5 MB memory limit stream to a temporary file, so memory stays bounded); ZIP bomb limit; stored under generated names outside the web root; downloaded only by recruiters as attachments | FR3.3, FR3.4, NFR5 |
| Errors | `DEBUG=false` by default; one error body; no stack traces | NFR1 |
| Secrets | Environment variables only; `.env` never committed; no default secret in code | team practice |
| Dependencies | Pinned lock files; `make audit` must show no high or critical issue | team practice |
| Logs | No passwords, tokens, CV contents, names or emails | NFR6 |

Not included because the brief does not ask for them: rate limiting or account lockout, two-factor sign-in, HTTPS (local only), virus scanning of CVs.

### Performance

The assignment sets no performance target (the earlier benchmark NFR9 was withdrawn), so none is invented here. The design avoids the usual slow spots:

- Lists are always paged (maximum 100 per page).
- Lists load related rows in the same query (`select_related`/`prefetch_related`) and the per-step counts come from one grouped query, so the number of queries does not grow with the page size.
- Indexes back the public list order, applicants by job and step, interviews by interviewer and the audit history (Database Schema).
- A test asserts the query count for the public job list and the applicants list stays fixed (`django_assert_max_num_queries`), so a regression is caught.
- Locks are held only inside short transactions and always in the same order (Core Workflows).

## Testing Strategy

Methodology is the team's `custom` posture: acceptance scenario tests first, then the code, then unit tests. Coverage floors: app Python ≥ 80% lines, browser JS ≥ 65% lines; never lowered.

### Test Pyramid

```text
          Playwright UI flows (e2e/)            few, slow, real browser
        API + scenario tests (pytest + DB)       every endpoint, every AC
   Unit tests of rules (pytest, no DB) + Vitest   many, fast
```

### Test Kinds

| Kind | Tool | Where | What it covers |
|---|---|---|---|
| Unit (Python) | pytest, no database (`rules.py` only) | `app/<area>/tests/test_rules.py` | Deadline cutoff, offer expiry, allowed moves, weekend check, overlap, openings left, email normalisation, CV validation (with fixture files) |
| Unit (JS) | Vitest, Node environment | `app/static/js/__tests__/` | CV pre-check, request building, 422 field mapping, apiClient status handling |
| Scenario (acceptance) | pytest-django + DRF test client | `app/<area>/tests/test_scenarios.py` | One test per acceptance criterion and edge case, named after it |
| API | pytest-django + DRF test client | `app/<area>/tests/test_api.py` | Every endpoint with good and bad input; status code and body |
| Concurrency | pytest-django with `transaction=True`, two threads with separate connections | `app/<area>/tests/test_concurrency.py` | Duplicate applications, interview clashes, last opening, simultaneous moves |
| Contract | pytest | `app/core/tests/test_openapi.py` | Regenerated schema equals committed `openapi.yaml` |
| UI | Playwright (desktop Chromium + phone size) | `e2e/tests/` | Search and apply (incl. kept answers on error), recruiter moves, scheduling with clash message, offer send and letter print view, interviewer completes |

### Naming and Examples

Tests are named after the criterion, for example:

```python
def test_refuses_an_application_at_0000_dhaka_time_on_the_day_after_the_deadline_date(): ...
def test_accepts_an_application_at_235959_dhaka_time_on_the_deadline_date(): ...
def test_two_simultaneous_sends_for_the_last_opening_one_succeeds_one_gets_409(): ...
```

```typescript
test("keeps every answer when the CV is refused", async ({ page }) => { /* ... */ });
```

### Test Data

- Factories (plain helper functions in `tests/factories.py`) build users, jobs, applications, interviews and offers with Bangla and English names.
- CV fixtures in `app/tests/fixtures/cv/` (real PDF, real DOCX, renamed image, fake `%PDF-` text, truncated PDF, XLSX renamed to `.docx`, ZIP without `word/document.xml`, empty file, 5 MB and 5 MB + 1 byte files generated at test time rather than committed).
- Time is passed into rules and services (`now=`), so boundary tests use exact instants.
- The QA checkpoints written with the user stories become regression tests; every bug fixed gets a test that would have caught it.

### Reports (option (a))

`make test` writes: `app/coverage/` (HTML + XML, Python and templates), `app/coverage-js/` (Vitest V8 HTML), `e2e/playwright-report/` (Playwright HTML report). Thresholds are enforced by `--cov-fail-under=80` and Vitest's `coverage.thresholds.lines: 65`.

## Coding Standards

Only the rules that prevent real mistakes in this project. Everything else follows the linters' defaults (Ruff, djLint, ESLint), with zero errors and no rule switched off to hide a warning.

### Critical Rules

- **Writes go through services:** views and serializers never call `.save()`, `.update()` or `.delete()` on models directly; a service does, inside `transaction.atomic`.
- **One clock:** never call `datetime.now()`, `timezone.now()` or `date.today()` outside `core/time.py`; pass `now` in.
- **Dhaka dates only through `core/time.py`:** never compute a cutoff with fixed `+6` arithmetic inline.
- **Lock order:** job → application → interview/offer, always (`select_for_update()`).
- **Scope by queryset:** staff querysets start from the caller's scope (for interviewers, `interviewer=request.user`); never fetch by id first and check ownership after.
- **Errors:** raise the domain errors from `core/errors.py`; never return a hand-built error `Response`; never catch `Exception` without re-raising or logging.
- **Constraint names are part of the contract:** renaming `one_application_per_person`, `no_interviewer_clash`, `no_applicant_clash` or `one_open_offer` requires updating the error mapping and its tests.
- **Rules stay pure:** `rules.py` imports no Django models, no database and no network.
- **No personal data in logs or audit details.**
- **API change ⇒ regenerate `openapi.yaml`** in the same commit.
- **Browser code:** logic in exported plain functions; `x-text`, never `x-html`; every request through `apiClient`.

### Limits (team practice)

Cyclomatic complexity ≤ 15 per function (Ruff `C901`); under 5% duplication; no dead code or debug lines (`print`, `console.log`, `breakpoint`); comments explain why, not what.

### Naming

| Element | Convention | Example |
|---|---|---|
| Python modules, functions, variables | snake_case | `deadline_cutoff_utc` |
| Python classes | PascalCase | `PipelineService` |
| Django models | singular PascalCase | `PipelineEvent` |
| Database tables | Django default `<app>_<model>` | `applications_application` |
| API paths | lower-case, plural nouns, kebab-case | `/api/v1/my/interviews` |
| JSON fields | snake_case (same as models) | `expires_on` |
| JS functions and variables | camelCase | `precheckCv` |
| JS files | kebab-case | `apply-form.js` |
| Templates | snake_case | `job_detail.html` |
| Tests | named after the criterion | `test_refuses_an_application_at_...` |

## Error Handling Strategy

### Error Flow

```mermaid
sequenceDiagram
  participant B as Browser (apiClient)
  participant V as DRF view
  participant S as Service
  participant DB as PostgreSQL
  participant H as core/errors handler
  B->>V: request
  V->>S: call
  S->>DB: write
  DB-->>S: IntegrityError (no_interviewer_clash)
  S-->>H: raises
  H->>H: map constraint name → Conflict("interviewer is busy at that time", field=starts_at)
  H-->>B: 409 { status, code, message, fields }
  B->>B: show message by the field, keep every answer
```

Text fallback: a service or the database raises; the one exception handler maps it to the shared error body; the browser shows the message next to the field and keeps the form's answers.

### Mapping

| Raised | Status | `code` |
|---|---|---|
| DRF `ValidationError`, `Invalid(field, msg)` | 422 | `validation_error` |
| `NotAuthenticated` | 401 | `not_authenticated` |
| `PermissionDenied` (wrong role) or failed CSRF check | 403 | `forbidden` (`csrf_failed` for CSRF) |
| `Http404`, `NotFound`, out-of-scope record | 404 | `not_found` |
| `Conflict` (state, stale version, disallowed move, closed job, no opening) | 409 | `conflict` (+ `current_step`, `allowed_moves` for moves) |
| `IntegrityError` on a named constraint | 409 | `duplicate_application`, `interviewer_clash`, `applicant_clash`, `open_offer_exists` |
| `IntegrityError` on any other constraint | 422 if it is a CHECK on input, else 500 | — |
| PostgreSQL deadlock (`40P01`) or lock timeout (`55P03`) | 409 | `try_again`, "Another change was made at the same time. Please try again." |
| Malformed JSON or form body (DRF `ParseError`) | 422 | `validation_error`, with `fields.non_field_errors` |
| `MethodNotAllowed` | 405 | `method_not_allowed`, with the `Allow` header |
| `UnsupportedMediaType` | 415 | `unsupported_media_type` |
| Database unreachable (health endpoint) | 503 | `unavailable` |
| Anything else | 500 | `server_error`, generic message, logged with a request id |

### Rules

- Messages are plain sentences for the user; they never contain SQL, stack traces, file paths or other people's data. A 404 never says whether the record exists.
- Every 500 is logged once with level ERROR, the request id, the path and the exception type (no request body); the response carries the same request id so it can be found in the log.
- Side effects roll back with the request: a move whose offer withdrawal fails changes nothing; a refused application leaves no CV file (deleted when the transaction fails, see Core Workflows 1).
- Template pages use the same mapping: 404 and 403 render their error pages; 500 renders `errors/500.html`.
- Tests: every row of the mapping table has an API test checking status and body.

## Monitoring and Observability

The system runs locally only, so there is no monitoring service, dashboard or alerting (team practice). Observability is limited to what helps the learner and the checker find a problem on their own machine:

- **Health:** `GET /api/v1/health` (200 / 503), used by the Compose health check; `docker compose ps` shows whether `db` and `app` are healthy.
- **Logs:** one line per event to stderr, read with `docker compose logs app`. Each line has the level, logger, request id, action and record ids, and never personal data (NFR6). Every response carries an `X-Request-ID` header so an error seen in the browser can be found in the log.
- **Audit trail:** PipelineEvent and AuditEntry answer "who changed what, when" inside the app (FR4.7).
- **Test reports:** the coverage and Playwright reports from `make test` are the quality view.

Not included because the brief and the local-only practice do not need them: metrics, tracing, error-tracking services, uptime alerts.

## Decisions Record

### The Brief's "You decide" Items

| Item | Choice | Reason | Where |
|---|---|---|---|
| Which moves between steps are allowed, and who may undo one | Recruiters only. Forward one step; back one step with a mandatory reason; any active step → Rejected or Withdrawn (Withdrawn with a reason, final); undo a rejection back to the step it came from with a mandatory reason; Hired final; every move audited and refused moves answer 409 with the allowed moves | A strict, predictable path the recruiter can still correct, with every correction explained and recorded | Q4, Q16, FR4.2–FR4.3, `allowed_moves` |
| What happens to existing applications when a published job's salary or type changes | Each application keeps a snapshot of the salary and type it was made under; a new offer uses the job's current terms and shows an explicit warning when they differ from the snapshot | Applicants are judged on what they applied for; the recruiter sees any difference before sending | Q5, FR1.6, FR3.6, FR6.3 |
| Database | PostgreSQL 17 | See Tech Stack, database choice reason | Tech Stack |

### Approved Business Decisions (Q1–Q26)

Full questions and answers: `requirements-analysis-questions.md`. Each was approved with answer A.

| Q | Decision |
|---|---|
| Q1 | Only recruiters and interviewers sign in; job seekers have no accounts; no Admin or Hiring Manager role |
| Q2 | An opening is filled when an applicant reaches Hired |
| Q3 | Steps Applied → Screening → Interview → Offer → Hired; exits Rejected and Withdrawn |
| Q4 | Allowed moves as in "You decide" above |
| Q5 | Snapshot on application; current terms with a warning on offers |
| Q6 | No interview may overlap any part of Friday or Saturday, Dhaka time |
| Q7 | Active offers plus hired never exceed openings, under concurrent requests |
| Q8 | Employment types: permanent and contract only |
| Q9 | Minimal clause catalogue: common, permanent-only, contract-only; no rule engine |
| Q10 | The recruiter records the candidate's response; Draft → Sent → Accepted / Declined / Expired / Withdrawn |
| Q11 | Sent and Accepted offers reserve an opening; Draft does not; no double counting at Hired |
| Q12 | Offers expire from 00:00 Dhaka time after their expiry date |
| Q13 | Move to Offer only after at least one completed interview |
| Q14 | Moving back from Offer withdraws the open offer, audited |
| Q15 | Interviewers see only their own interviews and complete them with a note; no moves |
| Q16 | Withdrawal recorded by the recruiter with a reason; final |
| Q17 | One application per person per job, even after Rejected or Withdrawn |
| Q18 | Job Draft → Published → Closed; auto-close at deadline or when full; reopen only with openings left and a future deadline |
| Q19 | Salary is a BDT range; the filter matches overlapping ranges |
| Q20 | Interview start and end, end after start, entered in Dhaka time, stored in UTC; no working-hours limit |
| Q21 | Rejected or Withdrawn invalidates the open offer and releases its opening; audited; counted once |
| Q22 | Only recruiters cancel or reschedule; reschedule repeats all checks; leaving Interview cancels Scheduled interviews; completion only after the end time |
| Q23 | Closing stops new applications only; past deadlines refused when publishing or changing a deadline |
| Q24 | An offer cannot be sent with an expiry date already passed (Dhaka) |
| Q25 | No phone field; length limits per field; working-day rule traced to its requirements |
| Q26 | Interview cancellation reasons optional; Accepted offers do not expire |

### Architecture Decisions Made in This SRS

| Decision | Reason | Alternatives rejected |
|---|---|---|
| Django + DRF + Templates + Alpine.js, one app | Person's experience and preference; one app to run and explain | Laravel; Vue 3 SPA |
| Django 5.2 LTS on Python 3.13 | Newest pair every chosen package supports | Django 6.1 (unsupported by three packages) |
| CV validation by parsing (pypdf, python-docx) | Proves the file really opens; no system library | Extension or header check only; python-magic |
| Alpine logic as plain functions, Vitest in Node | Testable without jsdom, which needs a newer Node | jsdom; no JS unit tests |
| Database constraints for duplicates, clashes and open offers; job row lock for openings | The only place that sees simultaneous requests | Checks in code only |
| Interview clash key = normalised applicant email across all jobs | Confirmed by the person on 2026-12-11 | Same application only |
| Gunicorn + WhiteNoise; health endpoint | Real serving with `DEBUG=false`; Compose health check; approved 2026-12-11 | `runserver`; Nginx container |
| Test reporting option (a) | Python and JS coverage plus the Playwright report | Coverage collected through Playwright |

### BMAD Folder Name

The assignment requires the BMAD folder `_bmad/`, while BMAD 4.44.3 installs into `.bmad-core/` and names that path 152 times across its files and commands. The framework lives unchanged in the real folder `_bmad/`, and `.bmad-core` is a committed relative symlink to it, so every BMAD path still resolves without copying or editing the framework. The BMAD installer is never re-run, because it would write into `.bmad-core`. Checked: 74 of 75 referenced paths resolve; the one miss (`data/technical-preferences.yaml`) is an upstream naming quirk, since the installed file is `.md`.

## Checklist Results Report

Architect checklist (`_bmad/checklists/architect-checklist.md`) run against this SRS on 2026-12-11, full-stack project, all sections applicable.

| Section | Result | Notes |
|---|---|---|
| 1. Requirements alignment | PASS | FR1–FR8 each mapped to components, endpoints and workflows; NFRs addressed (NFR9 withdrawn, no target invented) |
| 2. Architecture fundamentals | PASS | Diagrams with text fallbacks; layers and responsibilities named |
| 3. Tech stack and decisions | PASS | Versions pinned to lines and checked on PyPI/npm; alternatives recorded |
| 4. Frontend design | PARTIAL | Structure, patterns and routing defined; visual design waits for the UX Expert's front-end spec |
| 5. Resilience and operations | PASS | Error mapping, health check, logs; local-only by team practice |
| 6. Security | PASS | Auth, scoping, input/output, headers, files, secrets; exclusions stated |
| 7. Implementation guidance | PASS | Coding standards, testing strategy, dev workflow |
| 8. Dependencies | PASS | Compatibility table; `make audit` gate |
| 9. AI agent suitability | PASS | Small apps, pure rules, explicit file locations and naming |
| 10. Accessibility | PARTIAL | Assignment rules applied (labels, keyboard, phone); no WCAG target by the person's decision; UI tests cover keyboard flows only |

**Overall:** ready for development, with these follow-ups:

1. The UX Expert writes the front-end spec (personas come next in the assignment order).
2. ~~The architecture diagram and the ERD as their own files~~ — done: `aidlc-docs/inception/application-design/architecture-diagram.md` and `erd.md`.
3. ~~`srs.xlsx`~~ — done: `aidlc-docs/srs.xlsx`.
4. Library behaviour (not only versions), including DRF's 401 header behaviour and the Alpine CSP build's expression support, is re-checked against current documentation when the lookup service is available, before code generation.
