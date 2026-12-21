# Code Summary: U5 Manager numbers and lead history

BMAD agent: Developer (aidlc-developer-agent)
Sources: `code-generation-plan.md` (approved plan, followed as written; only step boxes ticked), `unit-test-instructions.md`, `functional-design/`, `nfr-design/`, `infrastructure-design/`.

## Built

- **Team** (`team/`): salesperson list in id order, paged 50; Overdue count (PLANNED, owner, Dhaka date before today) and weekly Done count (DONE, owner, `completed_at` in the Dhaka week window), computed on each read in one aggregate query per page. `GET /api/team` (manager only; 401, 403, then 422 naming `page`) and the team page `/team/`.
- **Week window** (`domain_shared/time_core.py`): `week_window(today)`, most recent Sunday 00:00 Dhaka to the next Sunday 00:00 Dhaka, half-open, in UTC.
- **History** (`history/`): `GET /api/leads/<id>/history` (401, then 404 for another salesperson's or a missing lead, then 422 for `page`, then the query), 50 per page in occurred-time then id order, each entry with actor name, `occurred_dhaka` labelled "Dhaka time" and the facts for its event type. History screen `/leads/<id>/history/`, linked from the lead page ("View history"). PUT, PATCH and DELETE on an entry answer 405 (no handler on the route).
- **Database** (migrations only; `makemigrations --check` reports no change):
  - `history/migrations/0003_lead_event_append_only.py`: row trigger refusing UPDATE and DELETE on the history table, statement trigger refusing TRUNCATE (BR5.11). The table is `history_leadevent`, the model's default name; the entities document calls it `lead_event`.
  - `followups/migrations/0002_guard_lead_and_terminal_rows.py`: the follow_up guard now refuses any change to `lead_id` on every row and to `completed_at` on DONE and CANCELLED rows (BR5.12). It replaces the function from U3; the trigger binding is unchanged.
- **Corrections** (all eight, see the plan's Summary):
  1. AC4.3.5: history times shown with the "Dhaka time" label (`history/services.py` through `dhaka_label`).
  2. Terminal-row immutability: `followups/migrations/0002_guard_lead_and_terminal_rows.py` (BR5.12).
  3. Unlocked read: comment in `followups/services.py` `_lock_and_read` (BR5.13).
  4. Repeat-run E2E isolation: `e2e/history.spec.mjs` creates its own lead with a run marker; `e2e/team.spec.mjs` only reads. Neither resets, truncates or deletes rows; the development database is not reset.
  5. Traceability: `traceability.json` maps every AC5.x.y, AC4.3.5 and NFR sub-ID to a plain file path; N/A rows carry a reason; the reverse list covers BR5.1 to BR5.14 and the upstream BR references.
  6. OpenAPI: `docs/api/openapi.yaml` exported and validated with `manage.py spectacular --file docs/api/openapi.yaml --validate --fail-on-warn` (exit 0).
  7. Audit sync: see Gaps (the supported command prints the history; it does not write `aidlc-docs/audit.md`).
  8. Course compliance: see Compliance below.

## Files changed or added

Application: `domain_shared/time_core.py`, `followups/services.py` (comment only), `followups/migrations/0002_guard_lead_and_terminal_rows.py`, `history/services.py`, `history/rules.py`, `history/serializers.py`, `history/views.py`, `history/pages.py`, `history/urls.py`, `history/migrations/0003_lead_event_append_only.py`, `team/__init__.py`, `team/apps.py`, `team/rules.py`, `team/services.py`, `team/serializers.py`, `team/views.py`, `team/pages.py`, `team/urls.py`, `crm/urls.py`, `crm/settings.py` (INSTALLED_APPS adds `team`), `pyproject.toml` (coverage source adds `team`), `Makefile` (`test-u5`), `templates/team/team.html`, `templates/history/history.html`, `templates/partials/header.html` (Team link for managers), `templates/leads/detail.html` (View history link), `docs/api/openapi.yaml`, `README.md`.

Tests: `tests/unit/test_team_rules.py`, `tests/unit/test_history_rules.py`, `tests/db/test_history_triggers.py`, `tests/api/conftest.py` (test-only flush helper, see below), `tests/api/test_team_api.py`, `tests/api/test_history_api.py`, `tests/api/test_history_pages.py`, `tests/screen/team.test.mjs`, `tests/screen/history.test.mjs`, `e2e/team.spec.mjs`, `e2e/history.spec.mjs`.

Not changed (plan listed them as possible touches): `domain_shared/locks.py` (the comment went into `followups/services.py`, where the read is), `static/js/crm-screen.js` (the new screens need no script; links and forms are native), `compose.yaml` (plan step 7.2: no change).

## Verification (run by the Developer)

| Check | Command | Result |
|---|---|---|
| Full suite | `make test` | exit 0 (final run) |
| API, unit and database tests | pytest in `make test` | 380 passed; API line coverage 95.47% (floor 80%) |
| Screen tests | Vitest in `make test` | 49 passed in 6 files; web line coverage 91.61% (floor 65%) |
| End-to-end | Playwright in `make test` | 11 passed (8 existing, 3 new U5: team keyboard read at 375 px, salesperson 403 and no team link, history by keyboard at 375 px) |
| U5 targeted run | `make test-u5` | exit 0 |
| Lint | `make lint` (Ruff check, Ruff format check, djLint lint and check, ESLint) | exit 0 |
| Dependency audit | `make audit` (pip-audit, npm audit) | exit 0; "No known vulnerabilities found"; "found 0 vulnerabilities" |
| Migrations | `manage.py makemigrations --check --dry-run` | exit 0; "No changes detected" |
| OpenAPI | `manage.py spectacular --file docs/api/openapi.yaml --validate --fail-on-warn` | exit 0 |

U5 test counts: unit 18 (team 9, history 9), database 8, API 51 (team 19, history 22, history and team pages 10), screen 8 (team 4, history 4), end-to-end 3.

## Failures met and fixed during the build (not left open)

- The first full run had 7 errors. Cause: the new statement trigger on the history table refuses TRUNCATE, and Django's flush after the four transactional tests (U2 and U3 concurrency tests) issues TRUNCATE. Fix: `tests/api/conftest.py` wraps Django's flush so the one history guard is switched off inside the flush's own transaction (ALTER TABLE DISABLE TRIGGER, flush, ENABLE TRIGGER, all in one transaction). The application never flushes; the guard stays in force for every other statement. The four concurrency tests then passed.
- The history screen returned 500 in the end-to-end run. Cause: the URL pattern pointed at a view name that did not exist. Fix: `history/urls.py` names `pages.history_page_view`. `tests/api/test_history_pages.py` now covers the screen over HTTP.
- In the test set, the TRUNCATE check needed deferred foreign-key checks to be run first (`SET CONSTRAINTS ALL IMMEDIATE`) so the statement trigger is what refuses it.

## Compliance (correction 8)

- No secret in code or committed files: scan of the Python, JavaScript, HTML, Makefile and YAML sources found no secret-like literal. No value from `.env` was printed or copied.
- No template placeholder line in a business document: the business documents are the `.xlsx` copies and the root `aidlc-docs` files; no angle-bracket placeholder line was found in them. The matches found by the scan are in earlier units' code summaries and a memory template comment, not business documents.
- No AI co-author in any file: scan for `Co-Authored-By` found no match outside the agent folders. No commit was made.
- No CI pipeline: `.github/` holds only `modernize/` runtime files, no workflow. U5 adds none.
- No hosted deployment: no deployment file added; `compose.yaml` unchanged.
- Coverage floors kept: API 80% and web 65% are unchanged in `Makefile`, `pyproject.toml` and `vitest.config.mjs`.
- Lock files committed: `requirements.lock` and `package-lock.json` are present and unchanged by U5.
- Tests in their own folders: `tests/unit`, `tests/api`, `tests/db`, `tests/screen` and `e2e/`, with config and fixtures in place.
- `_bmad/` and `aidlc-docs/` kept: present; the U5 mirror is under `aidlc-docs/construction/u5-numbers-history/`.
- No test always passes: every test asserts a value from the database or the response; no `assert True`.
- No linter rule switched off: no rule was added to ignore lists; `pyproject.toml` only gained `team` in the coverage source.

## Gaps and open items

- Audit sync (correction 7): `aidlc engine audit history` prints the full audit log as JSON on stdout (about 640 KB). It does not write `aidlc-docs/audit.md`, and the output is too large to write in one step. `aidlc-docs/audit.md` therefore still stops at the U4 record, as for U3 and U4. Recorded as a stated limitation in CONTEXT.md.
- Table name: the history table is `history_leadevent` (Django default). The entities document says `lead_event`. Renaming would need a model table change, which the plan did not name, so it was not done.
- OpenAPI: the 405 entry route has no methods, so the schema does not list it. The 405 is tested over HTTP.
- Open minor findings from the earlier reviews were not edited into the design record (they are design-stage wording items): functional `R-01` (BR5.7 sentence), infrastructure `R-01` (`makemigrations --check` row in the local checks), NFR design `R-01` (SC5.1 query shape) and `R-02` (time_core helper named for R5.1 and R5.2). The code follows the intent of each: the team page issues two queries per page (salesperson list and one aggregate), and the window and the Overdue date both use `time_core`.
- The nfr-design traceability file keeps its earlier GAP entries for NFR sub-IDs (a design-stage record, not changed by Code Generation).
- Process note: during this stage a few commands wrote files outside the project (an empty `/tmp` file that was removed), one shell `mkdir` was used to create a mirror folder, and one read-only git command was run by mistake. No git write operation was run; no commit or push was made.
- Pending human steps: the U5 completion approval and the final system verification are not run here. The plan approval recorded in `code-generation-questions.md` is `A. Approve Plan`.

## Suggested commit messages (for the person to make by hand)

- `feat: add team numbers page and API with Overdue and weekly Done counts (U5)`
- `feat: add lead history screen and API with Dhaka time labels (U5)`
- `feat: make lead history and follow-up terminal rows append-only in the database (U5)`
- `test: add team, history, trigger and end-to-end tests (U5)`
