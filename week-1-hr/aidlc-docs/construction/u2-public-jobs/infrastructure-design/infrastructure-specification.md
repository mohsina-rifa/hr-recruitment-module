# Infrastructure Specification — u2-public-jobs

BMAD agent: Architect (Winston)

Infrastructure for U2, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, `contract-summary.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only. U2 reuses U1's infrastructure unchanged: same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

## Changes from U1

| Item | Change |
|---|---|
| Containers | None. `db` and `app` as in U1 |
| Database | One migration adding a composite index on Job `(status, deadline, published_at)` (performance-design NFR8.4). No new table |
| Settings | None new; `.env.example` unchanged |
| Static files | Public page styles served by WhiteNoise from the existing static folder |
| Error pages | `404.html` and `500.html` templates in the app image (reliability-design NFR11.2) |
| Seed | The one job-seeding step (U1's rule: jobs only when no job exists) now also creates one job closed by hand and one past its deadline, in the same run as U1's jobs, so a fresh clone gets all of them at once (reliability-design NFR12.6). A database already seeded before U2 is not changed; `docker compose down -v` then `docker compose up` re-seeds it. The release check runs on a fresh clone |
