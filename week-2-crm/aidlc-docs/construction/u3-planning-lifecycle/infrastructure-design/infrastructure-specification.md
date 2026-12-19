# Infrastructure Specification: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `functional-spec.md` (U3 scope), `components.md` (Follow-ups), `logical-components.md`, `performance-design.md` (P3.1, P3.2), `reliability-design.md` (R3.2, R3.4), `security-design.md` (S3.3), `scalability-design.md` (SC3.2), U2 `infrastructure-specification.md`, `team.md` (Deployment: local only; one-command run).

## Deployment

| Facet | Choice | Rationale |
|---|---|---|
| Compute model | Docker Compose, local only; the two services built in U1 (database, application) | No new service is needed for follow-ups; team.md Deployment |
| Networking | Unchanged from U1 and U2 | As built in `compose.yaml` |
| Storage | The U1 named volume; the `follow_up` table, its partial unique index and its terminal-row trigger are added by migrations | R3.2, R3.4, S3.3 |
| Environments | Local only; no staging or production | C2, team.md Deployment |
| Sizing | None set; the SRS sets no volume target | scalability-design.md |

## Infrastructure Services

| Service | Role | Configuration | Notes |
|---|---|---|---|
| database | PostgreSQL 17 | Row locks through `select_for_update` (lock_lead, lock_planned); partial unique index on PLANNED rows; trigger on terminal rows | Needed for R3.2 and S3.3 |
| application | Django with Gunicorn | Start command unchanged: migrations, seed, then Gunicorn | R3.4 |

## Architecture decision (recorded)

- Two Compose services are kept (database, application), as recorded in U2. U3 adds no service, no queue and no cache.

## Not in U3

- Replication, backups and hosted infrastructure: not in the SRS and not allowed (C2).
