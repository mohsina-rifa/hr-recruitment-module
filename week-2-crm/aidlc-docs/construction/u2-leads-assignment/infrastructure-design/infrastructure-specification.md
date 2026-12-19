# Infrastructure Specification: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `functional-spec.md` (U2 scope), `logical-components.md`, `reliability-design.md` (R2.4, R2.5), `security-design.md` (S2.5), `scalability-design.md` (SC2.2), U1 `infrastructure-specification.md`, `team.md` (Deployment: local only; one-command run).

## Deployment

| Facet | Choice | Rationale |
|---|---|---|
| Compute model | Docker Compose, local only; the two services built in U1 (database, application) | No new service is needed for leads; team.md Deployment |
| Networking | Application published on localhost; the database port published on 127.0.0.1 only, so the test command can reach the Compose database | As built in U1 and verified in `compose.yaml` |
| Storage | The U1 named volume for the database data; the `lead` and `lead_event` tables are added by migrations | R2.4 |
| Environments | Local only; no staging or production | C2, team.md Deployment |
| Sizing | None set; the SRS sets no volume target | scalability-design.md |

## Infrastructure Services

| Service | Role | Configuration | Notes |
|---|---|---|---|
| database | PostgreSQL 17 | Row locks through `select_for_update`; a JSON field for the event detail; no replication | The lead row lock (C9) needs PostgreSQL |
| application | Django with Gunicorn | Start command: migrations, then seed (users, then sample leads when none exist), then Gunicorn | R2.4, R2.5 |

## Architecture decision (recorded)

- Two Compose services (database, application) are kept for the whole intent. The application container serves the API and the screen; static files come from WhiteNoise inside it. A separate web container is not built.
- Why: the course instructions found in the project ask for one command that builds and starts every service on a fresh clone, not for three containers; the screen is plain Django templates, so a web container would add a hop and no rule. Reduces services without losing a rule (team.md names API, database and web as the parts; all three exist, in two containers).
- If three separate containers turn out to be mandatory, that is a blocker to report, not a quiet change.

## Configuration

- Every setting comes from the environment; U2 adds none. Sample leads are made-up names and hold no secret (S2.5).

## Shared Infrastructure

| Shared Resource | Owner Unit | Consumer Units | Access Boundary |
|---|---|---|---|
| Database schema (tables lead, lead_event) | U2 | U3, U4, U5 | Leads writes `lead`; the History write service writes `lead_event`; others read through their component |

## Out of scope for U2

- Hosted or staging environments, load balancers, replicas (C2, scalability-design).
