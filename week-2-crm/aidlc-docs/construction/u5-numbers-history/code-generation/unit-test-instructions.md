# Unit Test Instructions: U5 Manager numbers and lead history

BMAD agent: Developer (aidlc-developer-agent)
Sources: `stories.md` (US5.1 to US5.4, AC4.3.5), `rules.md`, `code-generation-plan.md`, team Testing Posture (test-after).

## Command

- `make test-u5`: runs the U5 pytest files (database, unit, API) and the U5 Vitest screen tests.
- `make test`: the full suite, run before hand-in; writes the API and web coverage reports (API 80%, web 65%).
- `make lint` and `make audit`: run before hand-in.
- `manage.py makemigrations --check`: reports no change.

## Test files

- `tests/unit/test_team_rules.py` and `tests/unit/test_history_rules.py`: the week window (Wednesday 16 December 2026 gives 13 to 20 December; the Sunday 00:00 edges; a Saturday inside), and the rendering of facts on plain values; no database, no network (plan step 3.2 and 4.3).
- `tests/db/test_history_triggers.py`: UPDATE, DELETE and TRUNCATE on lead_event refused; `lead_id` change refused; `completed_at` change on a DONE row refused.
- `tests/api/test_team_api.py`: each endpoint once good and once bad input; authorization order; paging; the weekly Done window (AC5.2.1 to AC5.2.5: the Sunday 00:00 Dhaka edges, a Saturday inside the week, a Done planned in the window but completed after it, and a Done recorded after a read counted on the next read, R5.7); per-salesperson counts never mix (BR5.5).
- `tests/api/test_history_api.py`: each endpoint once good and once bad input; authorization order; paging; history order and Dhaka time labels (AC5.3.1 to AC5.3.4, AC4.3.5); 405 on edit and delete.
- `tests/api/test_history_pages.py`: the team and history HTML screens render for the right role; 404 and login redirects.
- `tests/screen/team.test.mjs` and `tests/screen/history.test.mjs`: section headings, empty message, the history labels.
- `e2e/team.spec.mjs` and `e2e/history.spec.mjs`: keyboard flow at 375 px; the run marker keeps repeat runs isolated.

## Acceptance

Each acceptance criterion and edge case of US5.1 to US5.4 and AC4.3.5 has a test named after it. No test always passes.
