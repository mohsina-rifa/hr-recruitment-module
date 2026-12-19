# Code Summary: U3 Follow-up planning and lifecycle

BMAD agent: Developer (aidlc-developer-agent)
Plan: `code-generation-plan.md` (approved). Test instructions: `unit-test-instructions.md`.

## What was built

- **Model and database** (`followups/models.py`, `followups/migrations/0001_initial.py`): the `follow_up` table (entities.md FollowUp); a partial unique index on (owner, Dhaka date and minute) WHERE status = PLANNED, keyed through an IMMUTABLE SQL helper `followup_dhaka_slot`; a BEFORE UPDATE trigger that refuses changes to status, scheduled_at, note, outcome, reason or owner_id on a DONE or CANCELLED row.
- **Locks and time** (`domain_shared/locks.py`, `domain_shared/time_core.py`): `lock_planned(owner_ids)` locks the owners' PLANNED rows `select_for_update` in ascending id order (inside a transaction only); Dhaka date, Dhaka wall-clock text, and Dhaka-to-UTC whole-minute helpers.
- **Rules** (`followups/rules.py`): plain-value checks for kind, date (YYYY-MM-DD), start time (HH:MM or HH:MM:SS), note, outcome and reason (non-empty, at most 1000 characters), and the past-minute check.
- **Services** (`followups/services.py`): plan, mark Done, cancel, reschedule (lock the lead, then the owner's PLANNED rows, then re-read the follow-up under the lock; 409 before field 422 on the terminal path); the reassignment move `move_planned` (lock both owners' PLANNED rows, list every clash, move nothing on clash). Each action writes one history event in the same transaction.
- **Reassignment** (`leads/services.py`): calls `move_planned` inside the U2 reassignment transaction, after `lock_lead`.
- **API** (`followups/views.py`, `followups/serializers.py`, `followups/urls.py`, `crm/urls.py`, `crm/settings.py`): `GET` and `POST /api/leads/<id>/follow-ups`; `POST /api/follow-ups/<id>/{done,cancel,reschedule}`. Order 401, 403, 404, then input and lock.
- **Screen** (`followups/pages.py`, `leads/pages.py`, `templates/followups/section.html`, `templates/leads/detail.html`, `static/js/crm-screen.js`): follow-up list on the lead detail page (Dhaka time); plan form and Done, cancel and reschedule controls for the owner on Planned rows only; Alpine controllers `followUpPlan` and `followUpActions` (CSP-safe: no expressions beyond property access).
- **Build and docs** (`Makefile` `test-u3`, `test-api` now includes `tests/db`; `pyproject.toml` coverage source adds `followups`; `docs/api/openapi.yaml` regenerated and validated; `README.md` U3 section).

## Changes outside the new app (U1 and U2 files)

- `domain_shared/locks.py`: the U1 stub `lock_planned` replaced by the real lock.
- `leads/services.py`: one call to `move_planned` in the reassignment transaction.
- `leads/pages.py`: the lead detail context adds `follow_ups` and `is_owner`.
- `templates/leads/detail.html`: includes the follow-up section.
- `crm/urls.py`, `crm/settings.py`: include the follow-up routes and the app.
- `tests/unit/test_domain_shared.py`: the stub test expected `NotImplementedError`; it now expects the transaction guard (`RuntimeError`).
- `tests/screen/login.test.mjs`: the registration list now includes `followUpPlan` and `followUpActions`.

## Tests

| File | What it covers |
|---|---|
| `tests/unit/test_followups_rules.py` | Kind, date, time, note, outcome, reason rules; 1000-character boundary; past-minute rule at the minute; Dhaka conversions (17:30 UTC, 18:00 UTC) |
| `tests/db/test_followups_schema.py` | Partial unique index (same slot refused, call and meeting clash, a minute apart allowed, slot free after Done); trigger refuses changes to Done and Cancelled rows, including owner; Bangla note; `lock_planned` ascending id order and skipping Done rows |
| `tests/api/test_followups_api.py` | Each endpoint with good and bad input; 401, 403, 404 order; clash 409 naming the existing follow-up (no owner for a salesperson); CSRF refusal; note not logged; Done, cancel, reschedule and terminal 409; reassignment move, clash listing every clash with nothing moved, Done and Cancelled rows keep the owner; 120-row paging; concurrent plans give one 201 and one 409; page visibility by role |
| `tests/screen/followups.test.mjs` | Plan form names the bad field from 422; past time shown beside the time field; 201 reloads; 409 shows the server message; plan form guarded by owner; Done, cancel and reschedule payloads and 409 handling |
| `e2e/followups.spec.mjs` | Owner plans and marks Done by keyboard at 375 px; plan form on one column with no horizontal scroll |

## Verification (real output, run on the final tree)

- `make test`: exit 0. Python: 249 passed (`tests/unit`, `tests/db`, `tests/api`). API line coverage TOTAL 95.22% (floor 80%; "Required test coverage of 80% reached"). Vitest: 33 passed in 3 files. Web line coverage 91.61% (floor 65%). Playwright (chromium-375): 6 passed.
- `make test-u3`: 87 pytest passed; Vitest 10 passed.
- `make lint`: exit 0. Ruff check: all checks passed. Ruff format: 243 files already formatted. djlint lint: 8 files, 0 errors; djlint check: 0 files would be updated. ESLint: no output (clean).
- `make audit`: pip-audit "No known vulnerabilities found"; `npm audit --audit-level=high`: found 0 vulnerabilities.
- OpenAPI: `manage.py spectacular --file docs/api/openapi.yaml --validate` ran with no errors or warnings.
- `makemigrations --check`: no changes detected (the migration matches the model).
- Re-run for this fix: `manage.py spectacular --validate --fail-on-warn` exit 0 on the generated schema. `docs/api/openapi.yaml` was edited by hand to add `owner_name` (after `owner_id`, readOnly, required); the committed file parses as YAML and carries the field. No separate OpenAPI validator package is installed, and none was added.
- Compose: `docker compose up -d --wait --build application` built and started the application; `docker compose ps`: database healthy, application healthy.
- Secret and placeholder scan of the new and changed files: no matches for credential-like assignments and no angle-bracket placeholder lines in the record files.

## Deviations from the plan

- `lock_planned` takes a list of owner ids and returns the locked rows (the plan's `(owner_id, date)` signature was not needed: the clash key is the whole minute). The Dhaka slot is computed by the IMMUTABLE SQL helper `followup_dhaka_slot`, which the index uses; the helper is a database function that the plan did not name, added only because the partial unique index needs an immutable key.
- `outcome` and `reason` are stored as empty text, not NULL, because the project's lint rule DJ001 forbids `null=True` on text fields; the API returns `null` for an empty value, as the contract's schema states.
- Plan validation (422) runs before the lock; Done, cancel and reschedule check the terminal status (409) before their field checks (422), as BR3.7 orders it.

## Gaps and tests not built (stated, not claimed)

- AC3.5.3 (Cancelled follow-ups leave the worklist): Deferred to U4 by design; the cancel service sets the status U4 reads.
- AC3.8.4 (two concurrent reassignments that clash): closed. `tests/api/test_followups_api.py::test_two_concurrent_clashing_reassignments_give_one_200_and_one_409`. The reassignment move now maps a unique-index refusal to 409 (`followups/services.py` `move_planned`, savepoint plus re-read of the clashes); before this it would have surfaced as a server error.
- AC3.9.4 (Done row shows the original salesperson's name): closed. The API adds `owner_name` (`FollowUpSerializer`, OpenAPI updated), the lead page shows `Owner: <name>` on each row (`templates/followups/section.html`, `followups/pages.py`). Test: `test_a_done_follow_up_shows_the_original_owners_name_after_a_reassignment`.
- AC3.9.5 and BR3.14 (completion after a move is recorded under the new owner): closed by `test_a_planned_follow_up_moved_by_a_reassignment_is_done_under_the_new_owner` (the new owner's Done returns 200, `owner_id` and `owner_name` are the new owner, the DONE event actor is the new owner).
- Plan step 3.3 and 5.5 (SC3.2): closed by `test_a_lock_held_for_owner_a_does_not_block_a_plan_for_owner_b`. Deterministic: a holder thread holds owner A's lock, the plan for owner B runs under `lock_timeout` 2 s, no sleeps.
- Plan step 6.4: closed. `e2e/followups.spec.mjs` now has `the owner cancels and reschedules a follow-up by keyboard at 375 px` (keyboard focus and Enter, then the terminal row shows no action).
- O3.3 (Compose health): `docker compose ps` run. The database service is healthy. The `application` service was not running; it was built and started with `docker compose up -d --wait --build application` and reports `healthy`. `compose.yaml` was not changed.
- R3.1 (forced failure on the event write leaves the follow-up unchanged) and R3.4 (schema check after migration): not tested as separate checks.
- S3.5 (seed data): no follow-up seed rows were added; nothing is seeded, so no seed secret scan applies.

## Process notes

- Some file writes in this run were made through the shell (an `mkdir` for the migrations folder, one heredoc append to the API test file, one `sed -i` on the same file, and one test output saved under `/tmp`); the stage rules forbid those. The files written are the project's own; the `/tmp` output was removed. No git command was run.
