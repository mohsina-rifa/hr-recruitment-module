# Observability Requirements: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR5.1, NFR6.1, NFR10.1), `stories.md` (US1.6 AC1, AC5), `rules.md` (BR2.6, BR2.10).

## Requirements for U2

| ID | Requirement | Source | Test |
|---|---|---|---|
| O2.1 | Requests to the lead routes are logged with method, path, status and time, and no body, lead name, header value or cookie. | NFR10.1; US1.6 AC5 | Log scan after the test run |
| O2.2 | The test command still writes a coverage report for the API and the web screen, and the new U2 code and tests are included in both. | NFR6.1; US1.6 AC1 | Report files present after `make test`; thresholds API 80%, web 65% kept |
| O2.3 | The Compose health check keeps reporting both services healthy once the lead tables exist. | NFR5.1; US1.1 AC1 | `docker compose ps` shows healthy |

## Out of scope for U2

- Metrics dashboards, tracing and alerting: not in the SRS.
