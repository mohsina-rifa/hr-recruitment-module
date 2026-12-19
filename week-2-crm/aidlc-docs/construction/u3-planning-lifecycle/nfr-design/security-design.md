# Security Design: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `security-requirements.md` (S3.1 to S3.6), `logical-components.md`, `functional-spec.md` (sections 2 to 6, 8).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| S3.1 | require_role and require_owner on each follow-up route | Order: 401, 403 (manager on a plan, Done, cancel or reschedule), 404 (not the lead's owner). The role check runs before any input is read. |
| S3.2 | Request serializers for plan, Done, cancel and reschedule | kind, date, time, note (at most 1000 characters), outcome and reason are checked on the server; a bad field returns 422 naming it and nothing is saved. |
| S3.3 | Status check under the lock, and the terminal-row trigger | The service re-reads status after the lock and returns 409 for Done or Cancelled; the database trigger refuses direct changes to the locked fields. |
| S3.4 | Owner-only read and log filter | Notes, outcomes and reasons are returned only to the owner and to managers; the request log filter (U1) keeps them out of logs. |
| S3.5 | Seed data | Sample follow-ups use made-up text; no secret is stored. |
| S3.6 | Django CSRF middleware (default) | Every plan, Done, cancel and reschedule post requires the CSRF token; tested by a post without it. |

## Not designed in U3

- Rate limiting: not in the SRS.
