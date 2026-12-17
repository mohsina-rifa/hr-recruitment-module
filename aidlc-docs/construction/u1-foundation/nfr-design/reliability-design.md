# Reliability Design — u1-foundation

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

| Requirement | Design |
|---|---|
| NFR12.1 | Compose `db` service with a `pg_isready` health check; the `app` waits for it, then its entrypoint runs `migrate`, then `seed` when `SEED_ON_START=true` (never deletes or updates; users created only if their email is absent; jobs only when no job exists), then Gunicorn; WhiteNoise serves static files |
| NFR12.2 | `make test` runs pytest with coverage (fail under 80), Vitest with V8 coverage (fail under 65) and Playwright (its `webServer` starts a fresh migrated and seeded app) |
| NFR12.3 | `GET /api/v1/health` runs `SELECT 1`; success 200 `{"status":"ok"}`, a database error 503 `unavailable` with no details |
| NFR2.1 | `USE_TZ=True`; `core/time.py` holds the only `now_utc`, `to_dhaka`, `dhaka_date` and `deadline_cutoff_utc`; services receive `now` from the view and pass it to rules; tests pass fixed instants |
| NFR10.1 | drf-spectacular generates the schema from the views; a test regenerates it and fails when it differs from the committed `app/openapi.yaml` |
| NFR12.5 | Docker Compose (`db`, `app`), Gunicorn, WhiteNoise and a root Makefile with `install`, `up`, `seed`, `test` and `lint` targets |
| NFR13.2 | Ruff, djLint, ESLint, jscpd, pip-audit and npm audit, each configured in the repo and run by `make lint` |
| NFR13.1 | `make lint` runs Ruff (with complexity ≤ 15), djLint, ESLint, jscpd (duplication under 5%), pip-audit and npm audit; the import-cycle test imports each area module, and the seed command, on its own |

**Recovery:** data lives on the `pgdata` named volume. Rollback is reverting to the previous working commit. Each transaction is atomic, so a failed request leaves nothing half-written.
