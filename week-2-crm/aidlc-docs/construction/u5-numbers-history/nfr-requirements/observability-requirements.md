# Observability Requirements: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR5.1, NFR6.1, NFR10.1), `stories.md` (US1.6 AC1, AC5), `rules.md` (BR5.9).
Requirement IDs traced here: NFR5.1, NFR6.1, NFR10.1.

## Requirements for U5

| ID | Requirement | Source | Test |
|---|---|---|---|
| O5.1 | Requests to the team and history routes are logged with method, path, status and time only; no note, outcome, reason or history detail (NFR10.1; US1.6 AC5). | NFR10.1 | Log test asserts the request record exists and the note text is absent |
| O5.2 | `make test` writes the API and web coverage reports including U5 code; the floors API 80% and web 65% are unchanged (NFR6.1; US1.6 AC1). | NFR6.1 | Report files present; thresholds unchanged |
| O5.3 | The Compose health checks keep both services healthy with the new triggers in place (NFR5.1). | NFR5.1 | `docker compose ps` shows healthy |

## Out of scope for U5

- Metrics, tracing and alerting: not in the SRS.
