# Security Design: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `security-requirements.md` (S5.1 to S5.7), `logical-components.md`, `functional-spec.md` (sections 2, 6, 8).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| S5.1 | require_role(MANAGER) on the team routes | The role check runs before any read; a salesperson gets 403, no sign-in gets 401. |
| S5.2 | History queryset check | The caller must be the lead's owner or a manager; another salesperson gets 404, and a missing lead gets the same 404. |
| S5.3 | Request serializer for `page` | Validated first; a bad value gives 422 naming `page`. |
| S5.4 | No edit or delete route; database triggers | PUT, PATCH, DELETE give 405; the triggers refuse UPDATE, DELETE and TRUNCATE on lead_event. |
| S5.5 | Follow-up trigger | Refuses changes to `lead_id` on any row and to `completed_at` on terminal rows. |
| S5.6 | Owner-only display | Notes, outcomes and reasons appear in history only to the owner and managers; the log filter keeps them out of logs. |
| S5.7 | Seed data | Sample data is made up; no secret. |

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (mapping in logical-components.md).
