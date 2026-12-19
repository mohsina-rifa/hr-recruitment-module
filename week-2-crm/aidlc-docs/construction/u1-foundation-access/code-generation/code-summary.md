# Code Summary: U1 Foundation and access

BMAD agent: Developer (aidlc-developer-agent)
Sources: `code-generation-plan.md`, `unit-test-instructions.md`, U1 functional, NFR and infrastructure design, `contract-summary.md` (C1, C6, C9).
Status: code and tests written. Nothing installed, built, linted or run in this step. Installs and runs happen in the next step, when the person approves them.

## What was built

- **Django project** (`crm/`): settings read every value from the environment; secure cookie flag from `SESSION_COOKIE_SECURE`; one API error handler (`crm/api_errors.py`) returning the ErrorBody shape, a generic 500 with no stack trace; a log filter (`crm/logging_filters.py`) that removes password, token and cookie values; a request log without body, headers or cookies; a Content-Security-Policy header for the Alpine CSP build.
- **Accounts** (`accounts/`): `AppUser` with the entities.md columns; framework password hasher via `set_password`; login (`POST /api/auth/login`) and logout (`POST /api/auth/logout`); session storage in the framework session table; the role and ownership checks `require_role` and `require_owner` in the fixed order 401, 403, 404; a session authentication class that checks CSRF only for a signed-in request.
- **domain_shared** (`domain_shared/`): `dhaka_now` (UTC+6, fixed offset), `normalize_minute` (seconds and microseconds set to zero, Dhaka time, naive datetimes refused), and the `lock_lead` and `lock_planned` signatures with no body yet (they raise `NotImplementedError` until U2 and U3).
- **Seed**: `python manage.py seed_users` loads one manager and three salespeople only when no user exists; passwords come from `SEED_MANAGER_PASSWORD` and `SEED_SALESPERSON_PASSWORD`.
- **Base screen**: login page and main layout (`templates/`), plain labels, keyboard order, single column at 375 px. Alpine.js CSP build with registered components (`static/js/crm-screen.js`), no inline script or expression.
- **Build and run**: root `Makefile` (`install`, `test`, `test-u1`, `lint`, `audit`), `Dockerfile` (Python 3.14 base), `.dockerignore` (covers `.git` and `.env`), `compose.yaml` (PostgreSQL 17 with health check; application waits for the database, then migrates, seeds and starts Gunicorn), `.env.example` (fake values only), `package.json`, `eslint.config.mjs`, `vitest.config.mjs`, `e2e/playwright.config.mjs`.
- **Tests** (written, not run): `tests/unit/` (no database, no network), `tests/api/` (each endpoint once with good and once with bad input; the permission probes use test-only routes in `tests/api/urls.py`), `tests/screen/` (Vitest, no browser), `e2e/` (Playwright, keyboard login and 375 px check). Test names follow the criteria map in `unit-test-instructions.md`.

## Versions

- Python 3.14 (`.python-version`, Dockerfile base image `python:3.14-slim`, `PYTHON_BIN ?= python3.14` in the Makefile). The existing `.venv` (Python 3.14.4) is used; `make install` installs into it.
- Django pinned to `Django==5.2.20` (approved). Other Python packages are version ranges in `requirements.txt` and `requirements-dev.txt`. Node packages are ranges in `package.json`.
- Lock files are not generated here. `make install` writes `requirements.lock` (pip freeze of the installed environment) and `package-lock.json` (npm install).

## How to run

1. `make install`: creates `.venv` if missing, copies `.env.example` to `.env` when `.env` is missing, installs Python and Node packages, installs the Chromium browser for Playwright, copies Alpine.js to `static/vendor/alpine.js`, and writes `requirements.lock`.
2. `docker compose up --build`: starts the database and the application on `http://localhost:8000`. Migrations and the seed run at start.
3. Sign in at `http://localhost:8000/login/` with `SEED_MANAGER_EMAIL` and `SEED_MANAGER_PASSWORD` from `.env`.

## Unit-scoped command

`make test-u1`. U1 is the first Unit and covers the whole application, so this runs the same suite as `make test`: pytest for unit and API tests with the API coverage report (floor 80%), Vitest for the screen with the web coverage report (floor 65%), and the Playwright end-to-end tests. Reports go to `reports/`.

Other commands: `make lint` (Ruff, djLint, ESLint), `make audit` (pip-audit and npm audit at high level).

## Deviations from the plan and design

1. **Missing credentials return 401, not 422.** The approved functional spec (section 3, step 3) says a blank or missing email or password is "no credential" and returns 401. A malformed email, or a non-text field, returns 422 naming the field. Plan step 5.1 and acceptance criterion AC1.4.1 are read with that rule.
2. **`AppUser` is a plain model, not Django's user model.** The columns follow entities.md exactly (`password_hash`, no `last_login`). The session holds only the user id, under the key `app_user_id`. Django's auth app is not installed, so no extra tables are added except `django_session`, which is the accepted framework dependency.
3. **Database port is published on loopback only** (`127.0.0.1:5432`). The infrastructure specification says "not published by default". Host-side `make test` needs the port. Nothing is exposed beyond the local machine.
4. **Permission tests use test-only probe routes** (`tests/api/urls.py`). U1 has no lead or follow-up records, so the role, ownership and 409 shapes are exercised through probe views. No product endpoint was added.
5. **The 500 error code is `server_error`.** The contract enum lists five codes and does not include a server-error code; the body shape is unchanged.
6. **The Bangla display check is in the API layer** (`tests/api/test_pages.py`) rather than the screen layer, because the name is rendered by the server. The criteria map lists it as "screen".
7. **Lock helpers raise `NotImplementedError`** until U2 and U3 implement them. The signatures match contract C9.
8. **Plan steps ticked:** all steps are ticked as written. Steps 2.4, 3.3, 4.4, 5.5 and 6.3 and 6.4 cover tests that are written but not yet run. Step 7.6 (lock files) and step 8.2 (`traceability.json`) are left unticked: the lock files are produced by `make install`, and the traceability file is written after the first run.
9. **Dockerfile build step** uses fake build-only values so `collectstatic` can load the settings; they are not used at run time.

## Gaps for the person to decide

- **The project `.gitignore` does not exclude `.env`, `node_modules/`, `__pycache__/`, `reports/`, `staticfiles/` or `static/vendor/`.** Team Forbidden rules require `.env` to stay out of Git. This file is the person's and was not edited. Please add those entries before the first commit that contains app code.
- **Docker must be running for `make test`** because the database runs in Compose.
- **No commit has been made.** The person makes every commit.

## Verification run (coordinator, Python 3.14.4 venv, Django 5.2.20)

- make install: passes (installs into .venv; writes requirements.lock; npm install writes package-lock.json).
- make test: API and unit tests 57 passed; API line coverage 90.99% (floor 80%); screen tests 12 passed (web floor 65%); e2e 2 passed (375 px and keyboard-only login).
- make lint: passes (Ruff check and format, djLint lint and check, ESLint).
- make audit: passes (pip-audit no known vulnerabilities; npm audit 0 vulnerabilities).
- docker compose up --build: database and application healthy; /login/ returns 200; a bad sign-in body returns 401. The stack was stopped after the check.

## Fixes made during verification

1. Login 422: a non-text field no longer hides a malformed email; every invalid field is named together (AC1.4.1).
2. Login form: method POST with a real action URL, so a fallback never sends credentials in the URL.
3. Alpine startup order: app.js is listed before Alpine's defer script, so the login components are registered before Alpine starts.
4. e2e server runs collectstatic before serving (WhiteNoise serves from staticfiles).
5. ESLint scope excludes .venv and .github; e2e files get browser globals. No rule was switched off.
6. Vitest and @vitest/coverage-v8 upgraded from 3.x to 5.1.2 to clear the npm audit findings.
7. Templates reformatted with djLint; two test files reformatted with Ruff.
8. Local .env sets POSTGRES_PORT=5436 because host port 5432 is used by another PostgreSQL on this machine. The default in .env.example stays 5432 for a fresh clone.
9. .gitignore: a project block was added below the AI-DLC block (.env, .venv/, node_modules/, __pycache__/, reports/, staticfiles/, static/vendor/, test-results/, playwright-report/, .pytest_cache/, .coverage, htmlcov/).

## Review notes (architecture reviewer, verdict READY)

- Login is deliberately CSRF-exempt for signed-out requests: a login POST carries no state worth planting, and the module docstring says so. CSRF is enforced for every signed-in request. Accepted as a documented minor point.
- Removed a no-op line in accounts/views.py flagged by the reviewer.

## Documentation and schema (after review)

- README.md at the project root: Setup, Usage and Test sections with the exact commands (make install, docker compose up --build, make test, make lint, make audit, the schema export command).
- docs/api/openapi.yaml exported with `manage.py spectacular --file docs/api/openapi.yaml --validate` (no errors). Login and logout now carry request and response shapes, error responses, and the session cookie scheme (accounts/serializers.py, accounts/views.py, accounts/authentication.py). Runtime behaviour is unchanged.
- Lint and the full suite pass after these edits (57 API and unit tests; 12 screen tests; 2 e2e tests; API coverage 91.33%).
- Regenerate the schema after every API change in a later unit; the same command is in README.md.
