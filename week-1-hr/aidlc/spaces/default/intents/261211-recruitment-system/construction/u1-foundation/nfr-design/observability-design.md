# Observability Design — u1-foundation

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

| Requirement | Design |
|---|---|
| NFR6.2 | A small middleware gives each request an id (`X-Request-ID`), puts it on every log line and in the 500 body; logs go to stderr through Python `logging`, one line per event (level, logger, request id, action, ids), as in the SRS |
| NFR12.4 | The health endpoint is the liveness signal, and the Compose health check uses it |
| NFR1.3 | Every error log line carries the stable error `code` from the shared body |

No metrics, tracing, dashboards or alerts are built, because the system runs locally only (team.md Deployment).
