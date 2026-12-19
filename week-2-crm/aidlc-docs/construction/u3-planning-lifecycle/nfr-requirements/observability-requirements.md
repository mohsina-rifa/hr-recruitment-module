# Observability Requirements: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR5.1, NFR6.1, NFR10.1), `stories.md` (US1.6 AC1, AC5), `rules.md` (BR3.15).

## Requirements for U3

| ID | Requirement | Source | Test |
|---|---|---|---|
| O3.1 | Requests to the follow-up routes are logged with method, path, status and time, and no note, outcome, reason, body or cookie. | NFR10.1; US1.6 AC5 | Log scan after the test run |
| O3.2 | `make test` writes the API and web coverage reports including U3 code; the floors API 80% and web 65% stay as they are. | NFR6.1; US1.6 AC1 | Report files present; thresholds unchanged |
| O3.3 | The Compose health check keeps both services healthy once the follow-up table exists. | NFR5.1; US1.1 AC1 | `docker compose ps` shows healthy |

## Out of scope for U3

- Metrics, tracing and alerting: not in the SRS.
