# Performance Design: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `performance-requirements.md` (P3.1, P3.2), `logical-components.md`, `functional-spec.md` (sections 3 to 6), `tech-stack-decisions.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| P3.1 | Follow-up list with the shared paging helper | One query per lead, ordered by scheduled time then id, offset and limit 50. `page` is validated first: below 1 or not an integer gives 422 naming `page`; a page past the last gives an empty `results` list. |
| P3.2 | Plan, Done, cancel and reschedule screens | Built on the U1 layout at 375 px. Each control is a native button or input so keyboard use works without extra script. |

## Budgets

The SRS sets no response-time target, so none is set here.

## Not designed in U3

- Caching of follow-up lists: not needed at the SRS volume.
