# Security Design: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `security-requirements.md` (S4.1 to S4.5), `logical-components.md`, `functional-spec.md` (sections 2 to 5).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| S4.1 | Worklist queryset filtered by the caller; require_role for salespeople | The query filters `owner_id` to the caller, so another salesperson's row never loads; a manager gets 403 before any read. |
| S4.2 | Serializer for `page` | Validated first; a bad value returns 422 naming `page` with no rows. |
| S4.3 | Read-only view | The GET path calls no write service and writes no event. |
| S4.4 | Owner-only display and the log filter (U1) | Lead names and notes appear only in the owner's worklist; the request log filter keeps them out of logs. |
| S4.5 | Seed data | Sample follow-ups use made-up text; no secret. |

## Not designed in U4

- Rate limiting: not in the SRS.

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (see logical-components.md for the mapping).
