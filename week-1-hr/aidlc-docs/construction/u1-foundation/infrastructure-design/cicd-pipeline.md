# CI/CD Pipeline — u1-foundation

BMAD agent: Architect (Winston)

Infrastructure for U1, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only: no cloud resources, no hosted CI, no staging or production. Later Units reuse it unchanged.

There is no hosted CI and no deployment pipeline (team.md Deployment). The local gate before every push is:

| Step | Command | Fails when |
|---|---|---|
| 1 | `make lint` | Any Ruff, djLint or ESLint error; complexity > 15; jscpd duplication ≥ 5% |
| 2 | `make audit` | A high or critical finding from pip-audit or npm audit (SRS Makefile Targets) |
| 3 | `make test` | Any test fails, including the import-cycle test (no module imports one that imports it back, seed command included); app coverage < 80%; browser JS coverage < 65%; the OpenAPI document differs from the code |
| 4 | Commit and push | The person reviews every line, commits with a typed message and pushes to `main`; the AI never runs git |

**Release:** the last commit on `main` before the deadline, checked on a fresh clone with `cp .env.example .env` (then set `DJANGO_SECRET_KEY` to any long random value), `make install`, `make test` and `docker compose up` (SRS release check).
