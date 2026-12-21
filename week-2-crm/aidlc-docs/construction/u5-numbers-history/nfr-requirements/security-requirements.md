# Security Requirements: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR2.1, NFR3.1, NFR10.1, NFR11.1, FR7.1, FR7.2, FR8.1, FR8.2), `functional-spec.md` (sections 2, 6, 8), `rules.md` (BR5.1, BR5.7, BR5.10, BR5.11).
Requirement IDs traced here: NFR2.1, NFR3.1, NFR10.1, NFR11.1.

## Requirements for U5

| ID | Requirement | Source | Test (named after its criterion) |
|---|---|---|---|
| S5.1 | The team page and team API are for managers only: a salesperson gets 403, no sign-in gets 401 (NFR2.1; BR5.1; AC5.1.3). | NFR2.1 | API tests per role |
| S5.2 | A lead's history is readable by its owner and by managers only; another salesperson's lead gives 404, and a lead that does not exist gives the same 404 (NFR2.1; BR5.7; AC5.3.5). | NFR2.1 | API tests: other salesperson 404; missing lead 404 |
| S5.3 | Inputs are checked on the server: `page` on the team and history routes (NFR3.1; BR5.2, BR5.8). | NFR3.1 | API tests: `page=0` and `page=abc` give 422 naming `page` |
| S5.4 | History is append-only at the application level (no edit or delete route; 405) and at the database level (UPDATE, DELETE and TRUNCATE refused) (NFR2.1; BR5.10, BR5.11; AC5.4.1 to AC5.4.4). | NFR2.1 | API test: PUT, PATCH, DELETE give 405; database tests for UPDATE, DELETE and TRUNCATE |
| S5.5 | The database refuses a change to `lead_id` on any follow-up and to `completed_at` on a terminal follow-up (NFR2.1; BR5.12). | NFR2.1 | Database tests for each guarded field |
| S5.6 | Notes, outcomes and reasons appear in history only to the owner and managers (NFR10.1; BR5.9). | NFR10.1 | API test: other salesperson's history 404 hides them |
| S5.7 | Sample data is made up and holds no secret (NFR11.1). | NFR11.1 | Seed file scan |

## Out of scope for U5

- New accounts, roles or permissions beyond the stories.
