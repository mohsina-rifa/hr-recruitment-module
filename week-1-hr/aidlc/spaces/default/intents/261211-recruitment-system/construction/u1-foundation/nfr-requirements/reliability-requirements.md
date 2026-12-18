# Reliability Requirements — u1-foundation

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

| ID | Requirement | Verified by |
|---|---|---|
| NFR12.1 | One command (`docker compose up`) starts the database and app; the app waits for a healthy database, runs migrations, then the seed when `SEED_ON_START=true` | AC1.1.1 (interim release check) |
| NFR12.2 | One command (`make test`) runs every test with coverage: API ≥ 80%, web ≥ 65% | AC1.1.4 |
| NFR12.3 | Health endpoint: 200 when the database answers, 503 `unavailable` with no details otherwise | AC1.1.6, AC1.1.7 |
| NFR2.1 | Instants stored in UTC; dates judged in Dhaka; only `now_utc()` reads the clock and `now` is passed into every time rule | AC1.5.1–AC1.5.3 boundary tests |
| NFR13.1 | Zero linter errors with no rule switched off, complexity ≤ 15, duplication < 5%, no high or critical vulnerability, no import cycle | `make lint`, import-cycle test |

**Availability and recovery:** local only, no uptime target. Data lives on a named Docker volume; rollback is reverting to the previous working commit; `docker compose down -v` is a destructive reset, not a rollback.
