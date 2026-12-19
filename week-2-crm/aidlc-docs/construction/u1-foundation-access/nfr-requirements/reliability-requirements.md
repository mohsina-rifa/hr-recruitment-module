# Reliability Requirements: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR3.1, NFR5.1), `stories.md` (US1.1 AC3, AC4; US1.4 AC4), `functional-spec.md` (section 8).

## Requirements for U1

| ID | Requirement | Source | Test |
|---|---|---|---|
| R1.1 | The application waits for the database through a health check before it starts serving. | NFR5.1; US1.1 AC1 | `docker compose up` on a fresh clone |
| R1.2 | The schema changes only through migrations. | NFR5.1; BR1.12; US1.1 AC4 | Schema check after a migration run |
| R1.3 | Seed users load only when no users exist, so a restart does not duplicate them. | BR1.12; US1.1 AC3 | Seed run twice; user count unchanged |
| R1.4 | An unexpected error never stops the server; the request fails with a generic 500 and the server keeps serving. | NFR3.1; BR1.7; US1.4 AC4 | Forced-error API test, then a second good request |
| R1.5 | Each test command runs without a hand-started database, using the Compose database or its own test database. | NFR5.1; team.md Code Style | `make test` on a fresh clone |

## Out of scope for U1

- Backup, failover and disaster recovery: not in the SRS.
