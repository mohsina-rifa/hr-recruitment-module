# Infrastructure Specification: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `functional-spec.md` (U4 scope), `components.md` (Worklist), `logical-components.md`, `performance-design.md` (P4.1, P4.2), `security-design.md` (S4.1 to S4.5), `reliability-design.md` (R4.2, R4.5), U3 `infrastructure-specification.md`, `team.md` (Deployment: local only).

## Deployment

| Facet | Choice | Rationale |
|---|---|---|
| Compute model | Docker Compose, local only; the two services from U1 (database, application) | U4 adds no service; team.md Deployment |
| Networking | Unchanged from U1 to U3 | As built in `compose.yaml` |
| Storage | No new table or index (R4.5) | The worklist reads the U3 follow_up table |
| Environments | Local only | C2, team.md Deployment |
| Sizing | None set; the SRS sets no volume target | scalability-design.md |

## Infrastructure Services

| Service | Role | Configuration | Notes |
|---|---|---|---|
| database | PostgreSQL 17 | Unchanged; the group reads use the U3 owner and status filter | No new index needed |
| application | Django with Gunicorn | Start command unchanged | R4.5: no migration |

## Architecture decision (recorded)

- Two Compose services are kept, as recorded in U2. U4 adds no service, queue or cache.

## Not in U4

- Replication, backups and hosted infrastructure: not in the SRS and not allowed (C2).
