# Monitoring Design: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `observability-design.md` (O1.1 to O1.5), `reliability-design.md` (R1.1), `infrastructure-specification.md`.

## Local monitoring only

- Health: each service's health check is shown by `docker compose ps` (O1.5).
- Logs: the request log and the error log are read from the container output (O1.1, O1.3). No log shipping.
- Coverage: the test command writes the reports (O1.4).
- No hosted monitoring, dashboards or alerting. The project runs locally only (C2).

## Checks a person runs

| Check | Command | Expected |
|---|---|---|
| Services healthy | `docker compose ps` | database and application show healthy |
| Logs hold no secret | log scan after `make test` | no password or token string (S1.6) |
| Coverage reported | `make test` | API and web coverage reports written (O1.4) |
