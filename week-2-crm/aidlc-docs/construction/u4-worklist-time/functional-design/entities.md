# Entities: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `requirements.md`, `components.md`, U3 `entities.md` (FollowUp), `rules.md` (BR4.1 to BR4.12).

U4 adds no table. The worklist is a read over the U3 FollowUp entity.

## Worklist view (computed, not stored)

| Field | Source | Notes |
|---|---|---|
| `dhaka_today` | Current time converted to Dhaka (BR4.3) | Read on every request |
| `group` | OVERDUE, TODAY or UPCOMING | Derived from the Dhaka date of `scheduled_at` (BR4.2) |
| `scheduled_dhaka` | `scheduled_at` converted to Dhaka | Display only |

## Read rule

- Filter: `owner_id` is the caller, `status` is PLANNED (BR4.1).
- Order within each group: `scheduled_at`, then `id` (BR4.5).
- Index: the U3 partial unique index on PLANNED rows serves the owner filter; no new index is added in U4.
