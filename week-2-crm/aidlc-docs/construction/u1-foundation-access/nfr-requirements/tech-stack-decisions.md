# Tech Stack Decisions: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `prd.md` section 7.1 (approved stack), `srs.md` (NFR5.1, NFR6.1), `team.md` (Testing Posture, Code Style, Deployment), `architecture-diagram.md` (ADR-1 to ADR-9).

## Decisions for U1

| Area | Choice | Why | Alternative rejected |
|---|---|---|---|
| Web framework | Django 5.2.20 (latest 5.2 LTS patch, declares Python 3.14 support) with Django REST framework | Approved stack; built-in sessions, password hashing and migrations, which U1 needs | A lighter micro-framework: more hand-built session and migration code |
| API schema | drf-spectacular | Generates the served document from the same routes as the contract (contract-summary section 8) | Hand-written schema: would drift from the routes |
| Screen | Django templates with Alpine.js (CSP build) | Approved stack; no build step for a simple screen | A single-page app: more code and a second runtime for one screen |
| Database | PostgreSQL 17 | Approved stack; row locks and partial unique indexes that U2 and U3 need | SQLite: no partial unique index with the lock behaviour required |
| Language | Python 3.14 (version change approved, message 5ba18b4f; replaces the 3.13 in the approved stack) | Existing project environment is Python 3.14.4; Django 5.2.20 supports it | Python 3.13: not installed here, and installing it was not approved |
| Test tools (Python) | pytest, pytest-django, pytest-cov | Approved stack; per-part coverage report | unittest only: weaker fixtures for database tests |
| Test tools (web) | Vitest with @vitest/coverage-v8; Playwright in its own `e2e/` folder | Approved stack; the screen has its own coverage floor of 65% | Jest: not in the approved stack |
| Lint and format | Ruff (Python), djLint (templates), ESLint (JavaScript) | Approved stack; linters report no errors before hand-in | None kept |
| Serving | Gunicorn behind WhiteNoise for static files | Approved stack; one container for the application | Runserver: not for a run |
| Containers | Docker Compose: application, database, web | NFR5.1: one command starts every service | Manual start: fails NFR5.1 |
| Audit | pip-audit and npm audit under `make audit` | team.md Code Style: no known high or critical vulnerable package | Skip audit: not allowed by team practice |

## Pinning rule (applies to U1)

- Exact dependency versions are pinned in the lock files when U1 is built (Foundation, Epic 1), not before. The lock files are committed (team.md).
- No version is fixed in this document.

## Out of scope for U1

- Hosted deployment and CI: not allowed (C2, team.md Deployment).

## Version change (approved)

- Person's approval: message 5ba18b4f. Use the existing Python 3.14 virtual environment; do not install uv or Python 3.13; use a compatible Django 5.2 LTS patch release.
- Python is 3.14 everywhere: local development, tests, and the Docker image base. The approved stack named 3.13; the functional requirements are unchanged.
- Django is 5.2.20. Its package metadata declares Python 3.14 support. Django 6.x is not used (not in the approved stack).
- Consequence for the lock files: they are generated under Python 3.14.4 in the project environment.
