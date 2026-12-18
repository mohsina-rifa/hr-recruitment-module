# CI/CD Pipeline — u2-public-jobs

BMAD agent: Architect (Winston)

Infrastructure for U2, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, `contract-summary.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only. U2 reuses U1's infrastructure unchanged: same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

No hosted CI and no deployment pipeline (team.md Deployment). The local gate before every push stays U1's: `make lint`, `make audit` and `make test` (pytest ≥ 80%, Vitest ≥ 65%, Playwright). U2 adds its tests to the same suites: public-page Playwright tests in `e2e/tests/`, and `makemigrations --check` confirms the new index migration is committed.
