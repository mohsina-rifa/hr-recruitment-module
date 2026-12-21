# Entities: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md`, `components.md`, U3 `entities.md` (FollowUp), U2 `entities.md` (LeadEvent), `rules.md` (BR5.1 to BR5.14).

## Stored (changed in U5)

| Entity | Change | Rule |
|---|---|---|
| LeadEvent (lead_event) | Database trigger refuses UPDATE and DELETE per row; a statement-level trigger refuses TRUNCATE | BR5.11 |
| FollowUp (follow_up) | Trigger guards `lead_id` on every row and `completed_at` on DONE and CANCELLED rows | BR5.12 |

## Computed (not stored)

| Name | Source | Rule |
|---|---|---|
| Overdue count | Count of the owner's PLANNED rows before the Dhaka date | BR5.3 |
| Weekly Done count | Count of the owner's DONE rows with `completed_at` in the window | BR5.4, BR5.5 |
| Week window | Most recent Sunday 00:00 Dhaka, to the next Sunday 00:00 Dhaka | BR5.4 |
| History entry view | LeadEvent with actor name and Dhaka time | BR5.8, BR5.9 |

## Read rules

- Overdue: owner, PLANNED, Dhaka date before today.
- Done: owner, DONE, `completed_at` in the UTC form of the window.
- History: lead, ordered by `occurred_at`, `id`.
