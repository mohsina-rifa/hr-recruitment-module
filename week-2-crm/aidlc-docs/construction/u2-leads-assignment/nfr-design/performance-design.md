# Performance Design: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `performance-requirements.md` (P2.1, P2.2), `logical-components.md`, `functional-spec.md` (sections 5 and 7).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| P2.1 | Lead list view with the shared paging helper | One query ordered by id with an offset and a limit of 50; the role filter (owner is the caller, for a salesperson) is part of the same query. `page` is validated first: below 1 or not an integer gives 422 naming `page`; a page past the last gives an empty `results` list. |
| P2.2 | Lead screens in the base layout | The create form, list and detail reuse the U1 layout and its 375 px rules; the owner's name comes from the same query as the lead, so the screen needs no second request. |

## Budgets

The SRS sets no response-time target, so none is set here.

## Not designed in U2

- Caching, async processing and a CDN: not needed for a simple screen and not in the SRS.
