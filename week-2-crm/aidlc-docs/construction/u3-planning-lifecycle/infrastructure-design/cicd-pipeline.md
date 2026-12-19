# CI/CD Pipeline: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C2: local execution only; no CI pipeline in this intent), `team.md` (Deployment: local only), `project.md` (Forbidden: never set up CI pipelines in this intent).

## Position

No CI/CD pipeline is set up for U3. Execution is local only (C2). The checks are run by hand with the Makefile targets.

## Local checks

| Step | Command | What it covers |
|---|---|---|
| Install | `make install` | Dependencies from the lock files; no hand-made `.env` |
| Test | `make test` | All tests, including the U3 follow-up tests, and coverage reports (API 80%, web 65%) |
| Lint | `make lint` | Ruff, djLint and ESLint; no rule switched off |
| Audit | `make audit` | pip-audit and npm audit |
| Start | `docker compose up` | Every service builds and starts |

## Not in scope

- Automatic builds on push, deployment and release pipelines (C2).
