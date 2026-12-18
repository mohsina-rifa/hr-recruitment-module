# Monitoring Design — u1-foundation

BMAD agent: Architect (Winston)

Infrastructure for U1, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only: no cloud resources, no hosted CI, no staging or production. Later Units reuse it unchanged.

| Signal | Source | Use |
|---|---|---|
| Liveness | `GET /api/v1/health` (200, or 503 `unavailable`) | The Compose health check and the person's quick check |
| Logs | Python `logging` to stderr, one line per event with the request id and error code, no personal data | `docker compose logs app` |
| Database health | `pg_isready` | Compose waits for it before starting the app |

No metrics, dashboards or alerts, because the system runs locally only.
