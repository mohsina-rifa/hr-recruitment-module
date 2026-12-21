# Observability Requirements: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR5.1, NFR6.1, NFR10.1), `stories.md` (US1.6 AC1, AC5), `rules.md` (BR4.11).

## Requirements for U4

| ID | Requirement | Source | Test |
|---|---|---|---|
| O4.1 | Requests to the worklist are logged with method, path, status and time only; no lead name, note or body. | NFR10.1; US1.6 AC5 | Log scan after the test run |
| O4.2 | `make test` writes the API and web coverage reports including U4 code; the floors API 80% and web 65% are unchanged. | NFR6.1; US1.6 AC1 | Report files present; thresholds unchanged |

## Out of scope for U4

- Metrics, tracing and alerting: not in the SRS.
