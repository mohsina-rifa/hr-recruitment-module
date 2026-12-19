# Scalability Requirements: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C1, NFR5.1), `unit-of-work.md` (U1, one application and one database).

## Position

The SRS sets no user count, data volume or growth target. The assignment scope is one application with one database and a simple screen (C1). U1 adds no scalability requirement, so none is invented.

## Requirements for U1

| ID | Requirement | Source | Test |
|---|---|---|---|
| SC1.1 | The application runs as one Gunicorn process group behind one database, as Compose defines it. | NFR5.1; C1 | `docker compose up` on a fresh clone |

## Out of scope for U1

- Load, replication and horizontal scaling.
