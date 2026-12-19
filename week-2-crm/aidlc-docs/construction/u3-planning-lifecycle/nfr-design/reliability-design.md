# Reliability Design: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `reliability-requirements.md` (R3.1 to R3.7), `logical-components.md`, `rules.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| R3.1 | One transaction per action | Plan, Done, cancel, reschedule and reassignment move each save their change and write the history event in one transaction; any failure rolls both back. |
| R3.2 | Lock order and partial unique index | lock_lead first, then lock_planned in ascending id order, then the insert or update. The partial unique index on PLANNED rows (owner, Dhaka date, minute) is the final guard; a violation maps to 409 and the body names the conflicting follow-up, found by a re-read under the lock. |
| R3.3 | Reassignment check before any write | Both owners' Planned rows are locked in ascending id order after the lead row, as BR3.12 requires; every clash is collected and returned in one 409; nothing moves when a clash exists. |
| R3.4 | Migrations | The follow_up table, index and trigger are created only by migrations. |
| R3.5 | Generic error handling (U1) | Unexpected errors return a generic 500 and no stack trace; the next request works. |
| R3.6 | Time helper | Stored in UTC to the minute; shown in Dhaka time (UTC+6); seconds dropped at input. |
| R3.7 | Unicode-safe text fields | note, outcome and reason are stored as UTF-8 text; the length check counts characters. |

## Not designed in U3

- Backup and failover: not in the SRS.
