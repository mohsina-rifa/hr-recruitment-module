# Monitoring Design — u3-apply

BMAD agent: Architect (Winston)

Infrastructure for U3, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, `contract-summary.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only.

| Signal | Source | Use |
|---|---|---|
| `application.apply` log events with `result` | app stderr (JSON, request id) | Count created, refused (by code) and `try_again` applies; no name, email or file name (observability-design NFR6.6) |
| `Application` rows per job | database | The applications a job received, read by U4 |
| `PRIVATE_MEDIA_ROOT/cvs` file count against `Application` rows | volume and database | A file without a row is an orphan from a crash before commit (reliability-design NFR12.8); checked by hand when needed (list the files in `/data/private/cvs` in the `app` container and compare with the `cv_file` values in the `Application` table; a name with no row is an orphan and may be deleted), no job runs for it |
| `/api/v1/health` | U1 | Unchanged single health signal |

No alerting: the system runs locally only (team.md Deployment).
