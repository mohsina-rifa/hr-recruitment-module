# Monitoring Design — u4-pipeline-screen

BMAD agent: Architect (Winston)

Infrastructure for U4, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only.

| Signal | Source | Use |
|---|---|---|
| `application.move` log events with `result` | app stderr (JSON, request id) | Count moves by result (`moved`, `conflict`, `stale`, `invalid`, `try_again`, `csrf_failed`, `not_found`). Many `try_again` results point to lock contention on a job. No names, emails or reasons are logged (observability-design NFR6.8). |
| `application.cv_download` log events | app stderr | Who downloaded which application's CV, by ids only. `missing` marks a row whose file is gone (observability-design NFR6.9). |
| `PipelineEvent` rows and `application.moved` audit entries | database | The full, unchangeable history of every move (reliability-design NFR12.12, observability-design NFR6.10). |
| `/api/v1/health` | U1 | The single health signal, unchanged. |

No alerting: the system runs locally only (team.md Deployment).
