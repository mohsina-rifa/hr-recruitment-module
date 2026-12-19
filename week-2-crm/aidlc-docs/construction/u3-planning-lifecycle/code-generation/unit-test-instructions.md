# Unit Test Instructions: U3 Follow-up planning and lifecycle

BMAD agent: Developer (aidlc-developer-agent)
Sources: `stories.md` (US3.1 to US3.9), `rules.md`, `code-generation-plan.md`, team Testing Posture (test-after).

## Command

- `make test-u3`: runs the U3 pytest files (database, unit, API) and the U3 Vitest screen test.
- `make test`: the full suite, run before hand-in; writes the API and web coverage reports (API 80%, web 65%).
- `make lint` and `make audit`: run before hand-in.

## Test files

- `tests/unit/test_followups_rules.py`: validation and time rules on plain values, no database, no network.
- `tests/db/test_followups_schema.py`: partial unique index, terminal trigger, Unicode text.
- `tests/api/test_followups_api.py`: each endpoint once good and once bad input; authorization order; CSRF; concurrency.
- `tests/screen/followups.test.mjs`: plan form names the bad field; manager has no plan control.
- `e2e/followups.spec.mjs`: keyboard flow at 375 px.

## Acceptance

Each acceptance criterion and edge case of US3.1 to US3.9 has a test named after it. No test always passes.
