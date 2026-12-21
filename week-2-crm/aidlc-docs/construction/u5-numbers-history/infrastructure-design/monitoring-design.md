# Monitoring Design: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `observability-design.md` (O5.1 to O5.3), `infrastructure-specification.md`.

## Local monitoring only

- Health: each service's health check is shown by `docker compose ps` (O5.3).
- Logs: the request log is read from container output (O5.1). No log shipping.
- Coverage: the test command writes the reports, including the U5 code (O5.2).
- No hosted monitoring, dashboards or alerting (C2).

## Checks a person runs

| Check | Command | Expected |
|---|---|---|
| Services healthy | `docker compose ps` | database and application show healthy |
| History triggers refuse change | database test run in `make test` | UPDATE, DELETE and TRUNCATE on lead_event are refused |
| Logs hold no note or history detail | log scan after `make test` | the marker is absent from the logs (O5.1) |
| Coverage reported | `make test` | API and web coverage reports written; floors kept (O5.2) |
