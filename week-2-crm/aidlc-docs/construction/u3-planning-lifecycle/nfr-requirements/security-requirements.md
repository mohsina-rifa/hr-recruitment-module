# Security Requirements: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR2.1, NFR3.1, NFR10.1, NFR11.1, FR2.1, FR3.1 to FR3.3, FR5.5), `functional-spec.md`, `rules.md` (BR3.1 to BR3.16).

## Requirements for U3

| ID | Requirement | Source | Test (named after its criterion) |
|---|---|---|---|
| S3.1 | Only the lead's owner, a salesperson, plans, marks Done, cancels or reschedules. A manager gets 403; another salesperson gets 404; the check order is 401, 403, 404. | NFR2.1; BR3.1; AC3.1.4, AC3.1.5, AC3.4.4, AC3.5.4 | API tests per route and role |
| S3.2 | Every input is checked on the server: kind, date, time, note, outcome, reason. A bad field returns 422 naming it and saves nothing. | NFR3.1; BR3.2, BR3.7, BR3.8; AC3.1.3, AC3.4.2, AC3.5.2 | API tests: one good and one bad input per endpoint |
| S3.3 | A terminal (Done or Cancelled) follow-up cannot be changed through the application, and the database refuses direct changes to its locked fields. | NFR2.1; BR3.10; AC3.6.1 to AC3.6.4 | Database test: a direct update on a terminal row is refused; API test: Done, cancel and reschedule on a terminal follow-up return 409 and change nothing |
| S3.4 | Notes, outcomes and reasons are shown only to the owner and to managers; they never reach a log. | NFR10.1; US1.6 AC5; FR3.2 | API test: a salesperson who does not own the lead gets 404 for a note, outcome or reason; log scan after the test run |
| S3.5 | Sample text is made up; the follow-up records hold no secret. | NFR11.1 | Seed file scan |
| S3.6 | CSRF protection on every plan, Done, cancel and reschedule post. | NFR2.1 (approved addition: Django CSRF default, recorded here) | API test: a signed-in post without the token is refused |

## Out of scope for U3

- The worklist visibility rules (U4) and the history read (U5).
