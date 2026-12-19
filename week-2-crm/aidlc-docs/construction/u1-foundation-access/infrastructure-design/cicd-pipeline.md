# CI/CD Pipeline: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C2: local execution only; no CI pipeline in this intent), `team.md` (Deployment: local only), `project.md` (Forbidden: never set up CI pipelines in this intent).

## Position

No CI/CD pipeline is set up in this intent. Execution is local only (C2). The checks that a pipeline would run are run by hand with the Makefile targets.

## Local checks (in place of a pipeline)

| Step | Command | What it covers |
|---|---|---|
| Install | `make install` | Dependencies from the lock files; no hand-made `.env` |
| Test | `make test` | All tests and coverage reports (API 80%, web 65%) |
| Lint | `make lint` | Ruff, djLint and ESLint; no linter rule switched off |
| Audit | `make audit` | pip-audit and npm audit |
| Start | `docker compose up` | Every service builds and starts |

## Not in scope

- Automatic builds on push, deployment and release pipelines (C2).
