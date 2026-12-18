# Tech Stack Decisions — u1-foundation

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

All choices are the approved SRS v1.1 stack; U1 introduces them and later Units reuse them.

| ID | Area | Choice | Why |
|---|---|---|---|
| NFR10.1 | API contract | DRF 3.18 with drf-spectacular 0.30; committed `app/openapi.yaml` checked by a test | AC1.1.5 |
| NFR5.8 | Web and sessions | Django 5.2 LTS on Python 3.13; custom user model from the first migration; `core.auth.SessionAuth` so DRF answers 401 | SRS Tech Stack, Authentication |
| NFR7.3 | Database | PostgreSQL 17 with `btree_gist`; row locks and named constraints | NFR7 |
| NFR4.1 | Bangla | UTF-8 end to end; text compared after Unicode normalisation | AC1.4.5 |
| NFR11.1 | Screens | Django templates with Alpine.js CSP build (vendored 3.17.6); real labels, keyboard use, 360 px wide; loading, empty and error states on the jobs panel; status shown in words, never by colour alone | NFR11; checked in U1 by AC1.4.16 and the sign-in and jobs-panel UI tests |
| NFR12.5 | Run and test | Docker Compose, Gunicorn, WhiteNoise, Makefile; pytest, pytest-django, pytest-cov; Vitest with V8 coverage; Playwright in `e2e/` | NFR12 |
| NFR13.2 | Quality | Ruff, djLint, ESLint, pip-audit, npm audit | NFR13 |
