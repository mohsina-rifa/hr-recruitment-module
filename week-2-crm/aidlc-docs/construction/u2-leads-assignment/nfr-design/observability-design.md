# Observability Design: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `observability-requirements.md` (O2.1 to O2.3), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| O2.1 | Request log middleware and log filter (built in U1) | The lead routes use the same middleware: method, path, status and time are logged; the body, lead name, headers and cookies are not. No U2 code writes a lead name to a log. |
| O2.2 | Test command and coverage config | `make test` runs the new U2 tests and writes the API and web coverage reports as before; the thresholds (API 80%, web 65%) are unchanged. |
| O2.3 | Compose health checks | The application health check keeps working once the lead tables exist; the migration runs before the check can pass. |

## Not designed in U2

- Metrics, tracing and alerting: not in the SRS.
