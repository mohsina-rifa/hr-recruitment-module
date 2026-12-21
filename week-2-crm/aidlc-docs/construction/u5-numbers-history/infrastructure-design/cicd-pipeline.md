# CI/CD Pipeline: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C2: local execution only), `team.md` (Deployment: local only), `project.md` (Forbidden: never set up CI pipelines in this intent).

## Position

No CI/CD pipeline is set up for U5. Execution is local only (C2). The checks are run by hand with the Makefile targets.

## Local checks

| Step | Command | What it covers |
|---|---|---|
| Install | `make install` | Dependencies from the lock files |
| Test | `make test` | All tests, including the U5 team and history tests and the trigger tests, and coverage reports (API 80%, web 65%) |
| Lint | `make lint` | Ruff, djLint and ESLint; no rule switched off |
| Audit | `make audit` | pip-audit and npm audit |
| Start | `docker compose up` | Every service builds and starts |

## Not in scope

- Automatic builds on push, deployment and release pipelines (C2).
