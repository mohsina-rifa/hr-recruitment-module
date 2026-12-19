# Scalability Design: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `scalability-requirements.md` (SC2.1, SC2.2), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| SC2.1 | Paged lead list | A page is a bounded query (limit 50), so the cost of one request does not grow with the number of leads. |
| SC2.2 | Row lock per lead | The reassign route locks only the one lead row it changes. Requests for other leads do not wait. |

## Scaling approach

One application and one database, as Compose defines them (C1). No horizontal scaling, queue or cache is designed; the SRS sets no volume target.
