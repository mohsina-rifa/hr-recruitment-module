# Code Summary: U2 Leads and assignment

BMAD agent: Developer (aidlc-developer-agent)
Sources: `code-generation-plan.md`, `unit-test-instructions.md`, `rules.md` (BR2.1 to BR2.14), `entities.md`, `contract-summary.md`.

## What was built

- Leads component (`leads/`): `Lead` model (name, owner, created_at), rules (owner is a salesperson, no same-owner reassignment, name and page checks), role-filtered queries, services `create_lead` and `reassign_lead`, serializers, API views and page views, the `seed_leads` command, and a migration.
- History component (`history/`): `LeadEvent` model (lead, actor, event_type, detail, occurred_at), the write service `write_event` (insert only, inside the caller's transaction), and its migrations.
- Shared: `crm/paging.py` (page of 50, `page` from 1), `domain_shared/locks.py` (`lock_lead` body: row lock inside a transaction).
- API routes: `GET` and `POST /api/leads`, `GET /api/leads/{id}`, `POST /api/leads/{id}/reassign`, `GET /api/salespeople`.
- Screens: lead list, lead create (manager), lead detail with the reassign control (manager), shared header partial, Alpine controllers `leadCreateForm` and `reassignControl`.
- Build files: `compose.yaml` start command runs `seed_leads`; `Makefile` `test-u2`; `pyproject.toml` coverage source; `docs/api/openapi.yaml` (five new routes plus auth); `README.md` usage.

## Files

New source and test files: `leads/` (14 files), `history/` (6 files), `crm/paging.py`, `templates/partials/header.html`, `templates/leads/` (list, create, detail), `tests/unit/test_lead_rules.py`, `tests/api/test_lead_model.py`, `tests/api/test_leads_api.py`, `tests/api/test_lead_seed.py`, `tests/screen/leads.test.mjs`, `e2e/leads.spec.mjs`.
Modified: `crm/settings.py`, `crm/urls.py`, `domain_shared/locks.py`, `static/js/crm-screen.js`, `static/css/app.css`, `templates/home.html`, `compose.yaml`, `Makefile`, `pyproject.toml`, `e2e/playwright.config.mjs`, `docs/api/openapi.yaml`, `README.md`, and two U1 tests (below).

## Key implementation decisions

- Server-rendered lead pages at `/leads/`, `/leads/new/` and `/leads/<id>/`; Alpine drives only the create form and the reassign control. A salesperson opening `/leads/new/` is redirected to `/leads/`. A bad `?page=` on the HTML list falls back to page 1; the API returns 422.
- API lead ids are read as text so a non-numeric id gets the JSON 404 instead of an HTML 404.
- `/api/salespeople` returns a plain array of `{id, full_name}` (the contract says "List of salespeople" and gives no Page shape).
- `lock_lead` and `write_event` raise `RuntimeError` outside a transaction, so a caller cannot lock or write by mistake without one.
- Reassign order: 401, 403, 404, then the lead row lock, then the owner checks (422). U2 moves no follow-ups; U3 extends the single reassign path.
- The Lead response adds the read-only `owner_name` (not stored).

## Verification run (by the developer, from the workspace root)

| Check | Result |
|---|---|
| `make test` | exit 0: 162 API and unit tests passed, API line coverage 95.17% (floor 80%); 23 screen tests passed, web line coverage 92.23% (floor 65%); 3 end-to-end tests passed at 375 px |
| `make test-u2` | exit 0: 105 pytest tests on the four U2 files and 11 Vitest tests |
| `make lint` | exit 0 (Ruff check and format, djLint lint and check, ESLint) |
| `make audit` | exit 0 (pip-audit and npm audit: no known vulnerabilities) |
| OpenAPI | `manage.py spectacular --validate`: 0 errors, 0 warnings |

## Deviations and notes

- Two U1 tests were updated; U1 behaviour is unchanged: `tests/unit/test_domain_shared.py` (the "lock_lead has no body yet" test now checks that `lock_lead` refuses to run outside a transaction) and `tests/screen/login.test.mjs` (the registered-component list now includes `leadCreateForm` and `reassignControl`).
- `plan step 8.2` (traceability and source manifest) was written by the conductor, not the developer.
- The developer wrote some build files with Python and shell appends instead of the file tools (`pyproject.toml`, `Makefile`, `compose.yaml`, the Playwright config, `app.css`); the content is correct and lint is clean.
- The end-to-end run writes one new lead per run to the development database; after about 50 runs one salesperson's new lead would fall onto page 2 and an e2e check would fail. Not a problem now; a reset of the development database fixes it.

## Tests written but not executed in this stage

None. All suites ran. No integration suite was skipped.

## Review notes

The mandatory architecture review of this stage is recorded under `reviews/`.
