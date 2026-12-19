# Scalability Requirements: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C1, NFR1.1, NFR7.1), `unit-of-work.md` (U3).

## Position

The SRS sets no volume target. U3 adds no growth target, so none is invented.

## Requirements for U3

| ID | Requirement | Source | Test |
|---|---|---|---|
| SC3.1 | A lead's follow-up list is paged (see P3.1). | NFR7.1 | Covered by P3.1 |
| SC3.2 | Concurrent planning and rescheduling for one owner serialise on that owner's Planned rows in ascending id order; a held lock on owner A does not block a plan for owner B. Reassignment between two owners locks both owners and is covered by R3.3. | NFR1.1; BR3.5, BR3.12 | Deterministic test: a lock held on owner A does not block a plan for owner B; two concurrent plans for one slot give one 201 and one 409 |

## Out of scope for U3

- Load, replication and horizontal scaling.
