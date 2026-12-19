# Scalability Design: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `scalability-requirements.md` (SC3.1, SC3.2), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| SC3.1 | Paged follow-up list | Bounded query (limit 50); cost of one request does not grow with the number of follow-ups. |
| SC3.2 | Row locks in ascending id order | Plan and reschedule lock only the owner's Planned rows; a lock held for owner A does not block owner B. Reassignment locks both owners' rows in ascending id order after the lead row. |

## Scaling approach

One application and one database, as Compose defines them (C1). No horizontal scaling, queue or cache is designed.
