# Monitoring Design: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `observability-design.md` (O4.1, O4.2), `infrastructure-specification.md`.

## Local monitoring only

- Health: each service's health check is shown by `docker compose ps`.
- Logs: the request log is read from container output (O4.1). No log shipping.
- Coverage: the test command writes the reports, including the U4 code (O4.2).
- No hosted monitoring, dashboards or alerting (C2).

## Checks a person runs

| Check | Command | Expected |
|---|---|---|
| Services healthy | `docker compose ps` | database and application show healthy |
| Logs hold no lead name | log scan after `make test` | the marker is absent from the logs (S4.4) |
| Coverage reported | `make test` | API and web coverage reports written; floors kept (O4.2) |
