# Scalability Design: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `scalability-requirements.md` (SC1.1), `logical-components.md`.

## Design

- The application container holds no state between requests: sessions are stored in the database, and uploads are not used in U1.
- Gunicorn runs the application; one process group per container as Compose defines it.
- The database is one PostgreSQL 17 service; no replica is designed (not required by the SRS).

## Logical checks

| Requirement | Design element | Check |
|---|---|---|
| SC1.1 | Compose service definition for the application | `docker compose up` on a fresh clone |
