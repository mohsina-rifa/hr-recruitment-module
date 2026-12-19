# Reliability Requirements: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR1.1, NFR3.1, NFR4.1, NFR5.1, FR2.3, FR3.3, FR5.4, FR8.1), `stories.md` (US3.1 to US3.9), `functional-spec.md` (sections 3 to 6), `rules.md`.

## Requirements for U3

| ID | Requirement | Source | Test |
|---|---|---|---|
| R3.1 | Planning, Done, cancel, reschedule and reassignment each run in one transaction with their history event: all or nothing. | NFR1.1; BR3.15; AC3.4.5, AC3.7.5 | Forced failure on the event write leaves the follow-up unchanged |
| R3.2 | Two requests for the same owner, date and minute give one success and one 409; a database unique index on PLANNED rows is the final guard. | NFR1.1; BR3.5; AC3.3.4, AC3.8.4 | Two concurrent plans: one 201, one 409; never two PLANNED rows in one slot |
| R3.3 | A reassignment that clashes changes nothing and names every clash. | NFR1.1; BR3.12; AC3.8.2, AC3.8.3 | API test: refused reassignment leaves owners and follow-ups unchanged |
| R3.4 | The follow-up table is created and its unique index and lock trigger are added only through migrations. | NFR5.1; US1.1 AC4 | Schema check after migration |
| R3.5 | An unexpected error never stops the server; the request fails with a generic 500 and the next good request works. | NFR3.1; BR1.7 | Forced-error API test, then a good request |
| R3.6 | Times are stored in UTC to the minute and shown in Dhaka time; seconds are ignored. Named cases: 17:30 UTC shows 23:30 Dhaka on the same date; 18:00 UTC is 00:00 the next Dhaka date; a clash across that midnight boundary is detected. | NFR4.1; BR3.16; AC3.2.5 | Unit tests for each named case; stored-value check |
| R3.7 | Note, outcome and reason keep Bangla and other Unicode characters unchanged from save to display; the 1000 limit counts characters, not bytes. | NFR8.1; BR3.2; AC3.1.3 | API test with a Bangla note, outcome and reason, returned unchanged; API test with 1000 Bangla characters accepted and 1001 refused with 422 naming the field |

## Out of scope for U3

- Backup, failover and disaster recovery: not in the SRS.
