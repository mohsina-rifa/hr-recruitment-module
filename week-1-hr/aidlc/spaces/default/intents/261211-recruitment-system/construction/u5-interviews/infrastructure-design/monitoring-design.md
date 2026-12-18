BMAD agent: Architect (Winston)

Infrastructure for U5, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only.

| Signal | Source | Use |
|---|---|---|
| `interview.schedule`, `interview.reschedule`, `interview.cancel` and `interview.complete` log events, each with `result` | app stderr (JSON, with the request id) | Count bookings by result (`ok`, `clash`, `conflict`, `invalid`, `try_again`, `csrf_failed`). Many `clash` results point to a busy interviewer. They log ids only (observability-design NFR6.11). |
| `interview.*` audit entries | database | Who scheduled, rescheduled, cancelled or completed each interview, and whether the pipeline cancelled it (observability-design NFR6.12). |
| `/api/v1/health` | U1 | The single health signal, unchanged. |

There is no alerting, because the system runs locally only (team.md Deployment).
