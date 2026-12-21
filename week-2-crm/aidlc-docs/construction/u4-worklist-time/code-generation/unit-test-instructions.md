# Unit Test Instructions: U4 Worklist and time

BMAD agent: Developer (aidlc-developer-agent)
Sources: `stories.md` (US4.1 to US4.4), `rules.md`, `code-generation-plan.md`, team Testing Posture (test-after).

## Command

- `make test-u4`: runs the U4 pytest files (unit, API) and the U4 Vitest screen test.
- `make test`: the full suite, run before hand-in; writes the API and web coverage reports (API 80%, web 65%).
- `make lint` and `make audit`: run before hand-in.

## Test files

- `tests/unit/test_worklist_rules.py`: Dhaka day bounds and grouping on plain values; no database, no network.
- `tests/api/test_worklist_api.py`: each endpoint once good and once bad input; authorization order; paging; actions from the worklist.
- `tests/screen/worklist.test.mjs`: section order; empty message; manager has no link.
- `e2e/worklist.spec.mjs`: keyboard flow at 375 px.

## Acceptance

Each acceptance criterion and edge case of US4.1 to US4.4 has a test named after it. No test always passes.
