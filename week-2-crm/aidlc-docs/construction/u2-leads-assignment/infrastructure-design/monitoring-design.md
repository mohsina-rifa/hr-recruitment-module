# Monitoring Design: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `observability-design.md` (O2.1 to O2.3), `reliability-design.md` (R2.4), `infrastructure-specification.md`.

## Local monitoring only

- Health: each service's health check is shown by `docker compose ps` (O2.3).
- Logs: the request log and the error log are read from the container output (O2.1). No log shipping.
- Coverage: the test command writes the reports, including the U2 code (O2.2).
- No hosted monitoring, dashboards or alerting. The project runs locally only (C2).

## Checks a person runs

| Check | Command | Expected |
|---|---|---|
| Services healthy | `docker compose ps` | database and application show healthy after the lead tables exist |
| Logs hold no lead name | log scan after `make test`, with a lead named by a test marker | the marker string is absent from the logs (S2.4) |
| Coverage reported | `make test` | API and web coverage reports written; API 80% and web 65% kept (O2.2) |
