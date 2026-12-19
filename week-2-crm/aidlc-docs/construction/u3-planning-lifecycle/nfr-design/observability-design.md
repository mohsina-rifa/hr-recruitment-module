# Observability Design: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `observability-requirements.md` (O3.1 to O3.3), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| O3.1 | Request log middleware and log filter (U1) | Follow-up routes log method, path, status and time only; note, outcome, reason, body and cookies are not logged. |
| O3.2 | Test command and coverage config | `make test` runs the U3 tests and writes the API and web coverage reports; thresholds (API 80%, web 65%) are unchanged. |
| O3.3 | Compose health checks | The application health check keeps working once the follow_up table exists. |

## Not designed in U3

- Metrics, tracing and alerting: not in the SRS.
