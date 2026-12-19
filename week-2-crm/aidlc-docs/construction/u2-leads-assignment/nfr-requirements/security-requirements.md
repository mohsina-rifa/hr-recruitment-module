# Security Requirements: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR2.1, NFR3.1, NFR10.1, NFR11.1, FR1.2, FR5.1, FR5.2), `functional-spec.md` (sections 2 to 5, 8), `rules.md` (BR2.1 to BR2.14).

## Requirements for U2

| ID | Requirement | Source | Test (named after its criterion) |
|---|---|---|---|
| S2.1 | Only a manager creates or reassigns a lead. A salesperson gets 403 whether the input is good or bad, before any input is read; the create form is not offered to a salesperson. | NFR2.1; BR2.1, BR2.2, BR2.8; AC2.2.1, AC2.2.2, AC2.2.3 | API tests: a salesperson calls create and reassign; the lead list is unchanged |
| S2.2 | A salesperson sees only own leads. Another salesperson's lead returns 404; a manager sees all. Checks run in the order 401, 403, 404 on the server. | NFR2.1; BR2.12, BR2.13; AC2.4.1, AC2.4.2, AC2.4.3 | API tests per route and role |
| S2.3 | Every input is checked on the server: `name` and `assignee` on create, `assignee` on reassign, `page` on the list. A bad field returns 422 naming it and saves nothing; the owner must be an existing salesperson. | NFR3.1; BR2.3 to BR2.5, BR2.9, BR2.14; AC2.1.1, AC2.1.2, AC2.1.3, AC2.2.5, AC2.3.2, AC2.3.4 | API tests: one good and one bad input per endpoint |
| S2.4 | Logs never hold a lead name, a request body or other personal data; they hold ids, method, path and status. | NFR10.1; US1.6 AC5 | Log scan after the test run, with a lead named by a test marker |
| S2.5 | The sample leads in the seed data are made-up and hold no real personal data and no secret. | NFR11.1; NFR10.1 | Seed file scan |
| S2.6 | A refusal (401, 403, 404, 422) has the one error body shape and never shows a stack trace. | NFR3.1; AC2.2.4 | API tests check the body of each refusal |
| S2.7 | Create and reassign from the screen carry CSRF protection, as the base layout already does. | Design default (Django); not stated in the SRS | API test: a signed-in POST without the token is refused |

## Not required by the SRS

- Audit export, per-lead sharing and field-level encryption: not in the SRS and not added.

## Out of scope for U2

- Authorization on follow-ups and the history read: U3 to U5.
