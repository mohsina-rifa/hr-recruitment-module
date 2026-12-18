# Reliability Requirements — u4-pipeline-screen

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U4's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Local run only; no uptime target applies (team.md, Deployment). Only what U4 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR12.11 | A move is all or nothing. Step, `rejected_from`, version, the history entry, the audit entry and the side effects (BR5.2) commit together or not at all. A refused move leaves no trace. | AC4.6.3, plus a test where a side effect fails and the move is rolled back |
| NFR12.12 | History cannot be changed after it is written: the model refuses saving an existing entry again and deleting one, the database refuses any UPDATE or DELETE of a row (so raw SQL cannot change it either), and no endpoint allows update or delete (405) | AC4.7.3, AC4.7.4; `test_ac4_7_4_the_database_refuses_raw_sql_that_edits_or_deletes_a_history_entry` |
| NFR12.13 | The seed adds pipeline moves only when no move exists yet; a second run changes nothing (BR6.1, as U2's NFR12.6) | Seed test run twice |
| NFR2.4 | Move times are stored as the UTC now passed in and shown in Dhaka time on the screen | AC4.7.2 |
