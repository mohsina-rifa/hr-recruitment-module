# Reliability Design: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `reliability-requirements.md` (R2.1 to R2.8), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| R2.1 | Create-lead transaction | One database transaction saves the lead and writes the CREATED event through the History write service (contract C8). If either fails, both roll back. |
| R2.2 | Reassign transaction | One transaction stores the new owner and writes the REASSIGNED event. A refusal (422) is raised before any write, so nothing changes and no event is written. |
| R2.3 | Lead row lock (`lock_lead`, contract C9) | The reassign route locks the lead row first (`select_for_update`), then reads the owner. The second of two concurrent requests waits, then sees the new owner. |
| R2.4 | Migrations | The `lead` and `lead_event` tables are created by migrations that run in the start command before Gunicorn. |
| R2.5 | Seed command | Loads sample leads only when no lead exists, so a restart never duplicates them. |
| R2.6 | API error handler (U1) | A failed request returns a generic 500; the worker keeps serving. |
| R2.7 | Time handling | `created_at` and `occurred_at` are stored in UTC; the screen shows Dhaka time through the U1 Dhaka core. |
| R2.8 | Text storage | Names are stored as entered in UTF-8; no transliteration or case folding on write. |

## Start order (unchanged from U1)

1. Database passes its readiness check.
2. Application: migrations, then seed (users, then sample leads), then Gunicorn.
3. Health reported for each service.

## Lock order

Lead row first. U3 adds the planned follow-up rows by ascending id after it (SRS 3.9). U2 takes only the lead row.
