# Monitoring Design — u2-public-jobs

BMAD agent: Architect (Winston)

Infrastructure for U2, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, `contract-summary.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only. U2 reuses U1's infrastructure unchanged: same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

| Signal | Source | Use |
|---|---|---|
| `job.closed`, `job.reopened` log events | app stderr (JSON, request id) | See who changed a job's state; no personal data |
| Audit entries `job.closed`, `job.reopened` | `AuditEntry` table | Who and when, for AC2.5.6 |
| `/api/v1/health` | U1 | Unchanged single health signal |
