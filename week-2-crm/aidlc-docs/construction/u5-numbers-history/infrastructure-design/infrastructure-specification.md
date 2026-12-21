# Infrastructure Specification: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `functional-spec.md` (U5 scope), `components.md` (Team and History), `logical-components.md`, `performance-design.md` (P5.1, P5.2), `reliability-design.md` (R5.5), `security-design.md` (S5.4, S5.5), `scalability-design.md` (SC5.2), U4 `infrastructure-specification.md`, `team.md` (Deployment: local only; one-command run).

## Deployment

| Facet | Choice | Rationale |
|---|---|---|
| Compute model | Docker Compose, local only; the two services from U1 (database, application) | U5 adds no service; team.md Deployment |
| Networking | Unchanged from U1 to U4 | As built in `compose.yaml` |
| Storage | The lead_event append-only triggers and the follow_up guard are added by migrations (R5.5) | S5.4, S5.5 |
| Environments | Local only | C2, team.md Deployment |
| Sizing | None set; the SRS sets no volume target | scalability-design.md |

## Infrastructure Services

| Service | Role | Configuration | Notes |
|---|---|---|---|
| database | PostgreSQL 17 | Row triggers on lead_event (UPDATE, DELETE), a statement trigger (TRUNCATE), and the follow_up guard on `lead_id` and `completed_at` | Needed for S5.4 and S5.5 |
| application | Django with Gunicorn | Start command unchanged | R5.5: migrations only |

## Architecture decision (recorded)

- Two Compose services are kept, as recorded in U2. U5 adds no service, queue or cache.

## Not in U5

- Replication, backups and hosted infrastructure: not in the SRS and not allowed (C2).
