# Security Requirements: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR2.1, NFR3.1, NFR10.1, NFR11.1, FR4.1), `functional-spec.md`, `rules.md` (BR4.1, BR4.7, BR4.11).

## Requirements for U4

| ID | Requirement | Source | Test (named after its criterion) |
|---|---|---|---|
| S4.1 | The worklist returns only the caller's own PLANNED follow-ups. A manager gets 403; a salesperson never sees another salesperson's row. | NFR2.1; BR4.1, BR4.7; AC4.1.3 | API test: another salesperson's row is absent; manager gets 403 |
| S4.2 | The `page` query is checked on the server; a bad value returns 422 naming `page` and returns no rows. | NFR3.1; BR4.6 | API test with `page=0`, `page=abc` |
| S4.3 | The worklist is read-only: opening it writes no row and no history event. | BR4.11 | API test: row count and event count are unchanged after a GET |
| S4.4 | Notes shown on the worklist are visible only to the owner and managers, and never reach a log. | NFR10.1; US1.6 AC5 | Log scan after the test run |
| S4.5 | Sample data is made up and holds no secret. | NFR11.1 | Seed file scan |

## Out of scope for U4

- The team views and the history read (U5).
