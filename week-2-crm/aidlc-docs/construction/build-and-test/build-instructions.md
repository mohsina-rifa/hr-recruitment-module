# Build Instructions

Stack (approved): Python 3.14, Django 5.2.20, Django REST Framework, drf-spectacular, PostgreSQL 17, Gunicorn, WhiteNoise, Node 22 (Alpine.js CSP build, Vitest, Playwright, ESLint), Ruff, djLint, pip-audit, npm audit, Docker Compose.

## 1. Prerequisites
- Docker with Compose v2 (`docker compose`).
- Python 3.14 (see `.python-version`) and Node 22 for host-side tests.

## 2. Environment
- `make install` copies `.env.example` to `.env` when `.env` is absent, creates `.venv`, installs `requirements-dev.txt`, writes `requirements.lock`, runs `npm install` from `package-lock.json`, installs the Playwright Chromium browser and creates `static/vendor`.
- `.env` holds local values only and is never committed. `.env.example` lists every setting with fake values.
- Host tests reach PostgreSQL on `127.0.0.1` at `POSTGRES_PORT` (default 5432 in `.env.example`).

## 3. Build commands
- Application image: `docker compose build application` (Dockerfile at the repository root; `.dockerignore` excludes `.git` and `.env`).
- Full stack: `docker compose up --build` builds and starts `database` (PostgreSQL 17, health-checked) and `application` (migrations, then seed of users and sample leads, then Gunicorn on `APP_PORT`).

## 4. Build verification
- `docker compose ps` shows both services `healthy`.
- `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:<APP_PORT>/login/` returns `200`.
- `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:<APP_PORT>/api/worklist` returns `401` without a session.

## 5. Static checks
- `make lint`: Ruff check and format, djLint lint and check, ESLint.
- `make audit`: pip-audit on `requirements.txt`, npm audit at high level.

## 6. Troubleshooting
- Port in use: set `APP_PORT` or `POSTGRES_PORT` in `.env`.
- Stale data in the development database causes E2E clashes on repeat runs. The E2E specs use a fresh lead and a random far-future slot per run; do not reset the development database to fix them.
- Stop the application container of the development stack with `docker compose stop application` when it is no longer needed.
