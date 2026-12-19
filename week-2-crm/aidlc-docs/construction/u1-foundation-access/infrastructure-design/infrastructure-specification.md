# Infrastructure Specification: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `functional-spec.md` (U1 scope), `logical-components.md` (components to deploy), `components.md` (Accounts, domain_shared), `performance-design.md` (screen at 375 px), `reliability-design.md` (R1.1 to R1.5), `security-design.md` (S1.7), `team.md` (Deployment: local only; one-command run), `scalability-design.md` (SC1.1).

## Services (Docker Compose, local only)

| Service | Role | Port (local) | Start rule | Health check |
|---|---|---|---|---|
| database | PostgreSQL 17 | not published by default | starts first | readiness query |
| application | Django with Gunicorn; runs migrations and seed before Gunicorn | published on localhost for the screen and the API | starts after the database is healthy | HTTP check on the login page |
| web | static files served by WhiteNoise inside the application container; no separate web service | none | not separate | not separate |

Note: `team.md` names three services (API, database, web). The design puts the screen and the API in one application container, served by WhiteNoise, so the web part is not a separate container. This reduces services without losing a rule.

## Configuration

- Every setting comes from the environment. The Compose file reads `.env`; the Makefile creates `.env` from `.env.example` when it is missing.
- `.env` is never committed (S1.7). `.env.example` holds fake values for every setting.
- Database name, user and password are settings, with fake example values in `.env.example`.

## Storage

- One named volume for the database data. No other volume is needed for U1.

## Out of scope for U1

- Hosted or staging environments (C2, team.md Deployment).
- Load balancers, multiple containers and replicas (scalability-design).
