# Monitoring Design: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `observability-design.md` (O3.1 to O3.3), `reliability-design.md` (R3.2), `infrastructure-specification.md`.

## Local monitoring only

- Health: each service's health check is shown by `docker compose ps` (O3.3).
- Logs: the request log and the error log are read from container output (O3.1). No log shipping.
- Coverage: the test command writes the reports, including the U3 code (O3.2).
- No hosted monitoring, dashboards or alerting (C2).

## Checks a person runs

| Check | Command | Expected |
|---|---|---|
| Services healthy | `docker compose ps` | database and application show healthy after the follow_up table exists |
| Logs hold no note text | log scan after `make test`, with a note marker written by a test | the marker is absent from the logs (S3.4) |
| Coverage reported | `make test` | API and web coverage reports written; API 80% and web 65% kept (O3.2) |
