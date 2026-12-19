# CRM Sales Follow-ups

A follow-up tool for Acme Tees. Salespeople record and track planned calls for their own leads. A manager sees every lead, assigns and reassigns leads, and reviews team numbers. This repository holds the first delivered unit, U1 (foundation and access): the Django API and database, sign-in with roles, seed data, and the login screen.

Times are stored in UTC and shown in Dhaka time (UTC+6).

## Setup

Requirements: Python 3.14, Node.js 22 LTS with npm, and Docker with Docker Compose.

```bash
make install
```

`make install` creates the project virtual environment in `.venv`, copies `.env.example` to `.env` when `.env` is missing, installs the Python and JavaScript packages, and installs the Chromium browser used by the end-to-end tests. The values in `.env.example` are fake. Set real local values in `.env` only, and never commit `.env`.

If port 5432 is already in use on your machine, set `POSTGRES_PORT` in `.env` to a free port. Compose publishes the database on that port.

## Usage

Start the database and the application with one command:

```bash
docker compose up --build
```

Then open http://localhost:8000/login/ and sign in with a seeded account:

- Manager: `manager@example.test`, password from `SEED_MANAGER_PASSWORD` in `.env`.
- Salesperson: `salesperson1@example.test`, password from `SEED_SALESPERSON_PASSWORD` in `.env`.

The seed data loads once on first start and adds nothing on later starts.

The API schema is committed at `docs/api/openapi.yaml`. To regenerate it after an API change:

```bash
set -a; . ./.env; set +a; .venv/bin/python manage.py spectacular --file docs/api/openapi.yaml --validate
```

## Test

Docker must be running, because the tests use the Compose database.

```bash
make test
```

`make test` runs the API and unit tests with pytest (API line coverage must reach 80%), the screen tests with Vitest (web line coverage must reach 65%), and the browser tests with Playwright. Coverage reports are written to `reports/`.

Other checks:

```bash
make lint    # Ruff, djLint and ESLint; all must report no errors
make audit   # pip-audit and npm audit; no known high or critical issues
```
