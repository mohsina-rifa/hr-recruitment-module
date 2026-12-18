# CI/CD Pipeline — u3-apply

BMAD agent: Architect (Winston)

Infrastructure for U3, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, `contract-summary.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only.

No hosted CI and no deployment pipeline (team.md Deployment). The local gate before every push stays U1's: `make lint`, `make audit` and `make test` (pytest ≥ 80%, Vitest ≥ 65%, Playwright). U3 adds its tests to the same suites:

- pytest: AC-named apply scenario tests, CV-check unit tests with the committed fixtures, concurrency tests for duplicate and apply-versus-close, the file-cleanup tests and the seed tests. Tests write CVs to a temporary `PRIVATE_MEDIA_ROOT` per test, never to the real folder.
- Vitest: the apply form script (browser checks, sending state, keeping answers).
- Playwright: apply with JavaScript on and off, a refused CV keeping the answers, the duplicate message, the confirmation.
- `make audit` covers the new `pypdf` and `python-docx` pins.
- A missing `Application` migration is caught by a pytest test that runs `makemigrations --check --dry-run` through Django's `call_command`, so `make test` fails on it; the Makefile itself is unchanged.
