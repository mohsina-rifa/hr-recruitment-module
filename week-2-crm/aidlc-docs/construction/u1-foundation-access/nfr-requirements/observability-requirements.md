# Observability Requirements: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR5.1, NFR6.1, NFR10.1), `stories.md` (US1.2 AC5, US1.6 AC1, AC5), `rules.md` (BR1.8).

## Requirements for U1

| ID | Requirement | Source | Test |
|---|---|---|---|
| O1.1 | Every request is logged with method, path, status and time, and no body, header value or cookie. | NFR10.1; BR1.8 | Log scan after the test run |
| O1.3 | Unexpected server errors are logged with the error class and a request identifier, and no personal data. | NFR10.1; BR1.7 | Forced-error test; log check |
| O1.4 | The test command writes a coverage report for the API and the web screen. | NFR6.1; US1.6 AC1 | Report file present after `make test` |
| O1.5 | The Compose health check reports each service as healthy once it has started. | NFR5.1; US1.1 AC1 | `docker compose ps` shows healthy |

## Out of scope for U1

- Metrics dashboards, tracing and alerting: not in the SRS.
