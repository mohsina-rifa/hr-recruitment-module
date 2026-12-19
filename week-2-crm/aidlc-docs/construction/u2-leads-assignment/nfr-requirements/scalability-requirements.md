# Scalability Requirements: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C1, NFR1.1, NFR7.1), `unit-of-work.md` (U2).

## Position

The SRS sets no user count, data volume or growth target. The assignment scope is one application with one database (C1). U2 adds no growth target, so none is invented. The one scale-related rule is that a list that can grow is paged.

## Requirements for U2

| ID | Requirement | Source | Test |
|---|---|---|---|
| SC2.1 | The lead list is paged so that its size does not grow with the number of leads (see P2.1). | NFR7.1; BR2.14 | Covered by the P2.1 test |
| SC2.2 | Two requests that change the same lead run one after the other through a lead row lock, and requests for different leads do not wait for each other. | NFR1.1; BR2.11 | Concurrency test on one lead; a second lead is changed while the first is locked |

## Out of scope for U2

- Load, replication and horizontal scaling.
