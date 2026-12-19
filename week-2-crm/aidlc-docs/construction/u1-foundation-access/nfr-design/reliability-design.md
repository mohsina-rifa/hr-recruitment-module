# Reliability Design: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `reliability-requirements.md` (R1.1 to R1.5), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| R1.1 | Compose health checks | The database reports healthy by running a readiness query; the application service starts after that check passes |
| R1.2 | Start command | The application's start command runs migrations before Gunicorn starts; no schema change is made by hand |
| R1.3 | Seed command | Loads the seed users only when no user exists at all; if any user exists the command does nothing, so a restart never adds or duplicates users. |
| R1.4 | API error handler (security-design S1.8) | A failed request returns a generic 500; the worker keeps serving the next request |
| R1.5 | Makefile test target | Uses the Compose database service, or its own test database created per run, so no hand-started database is needed |

## Start order

1. Database starts and passes its readiness check.
2. Application starts: migrations, then seed (only when no users exist), then Gunicorn.
3. Health reported for each service.
