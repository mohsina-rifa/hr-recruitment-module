# Observability Requirements — u1-foundation

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

| ID | Requirement |
|---|---|
| NFR6.2 | Each request gets a request id; unexpected errors are logged with it and the id is returned in the 500 body; log lines hold ids and codes only, no personal data |
| NFR12.4 | `GET /api/v1/health` is the one health signal (database reachable or not) |
| NFR1.3 | Every 4xx and 5xx answer uses the shared error body with a stable `code`, so failures can be counted by code |

No metrics stack, tracing or alerting is set: the system runs locally only (team.md Deployment).
