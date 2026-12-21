# Logical Components: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `functional-spec.md`, `rules.md`, `entities.md`, `components.md` (Team and History), `tech-stack-decisions.md`, the U5 NFR requirement files.

## Components

| Component | What it holds | Depends on |
|---|---|---|
| Team service | Team list (salesperson accounts, id order, paged 50); per-salesperson Overdue count and weekly Done count, computed on read | Accounts (role), FollowUp (U3), time_core (Dhaka day and week window, U4) |
| Team views and page | GET `/api/team` (manager only; `page` check) and the team page | Accounts (require_role), Team service |
| History service | Lead history read: entries in occurred-time then id order, paged 50; actor name and Dhaka time per entry; facts per event type | History (LeadEvent), Leads (owner check), time_core (label) |
| History views and page | GET `/api/leads/<id>/history` (owner or manager; 404 otherwise; 404 for a missing lead; `page` check) and the history screen; PUT, PATCH, DELETE return 405 | Accounts, Leads, History service |
| Append-only guard (database) | Triggers on lead_event refusing UPDATE and DELETE per row and TRUNCATE per statement; trigger on follow_up guarding `lead_id` on every row and `completed_at` on terminal rows | PostgreSQL |
| Unlocked read (documented) | `_lock_and_read` reads `lead_id`, which the guard makes immutable; the comment states it | FollowUp services (U3) |

## Not in U5

- New features beyond the stories.

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (mapping in logical-components.md).
