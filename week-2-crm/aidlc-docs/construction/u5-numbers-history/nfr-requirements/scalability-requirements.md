# Scalability Requirements: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C1, NFR1.1, NFR7.1), `unit-of-work.md` (U5).
Requirement IDs traced here: NFR1.1, NFR7.1.

## Position

The SRS sets no volume target. U5 adds no growth target.

## Requirements for U5

| ID | Requirement | Source | Test |
|---|---|---|---|
| SC5.1 | Team counts are computed on read by bounded queries (one count per salesperson on the page), so no stored counter must be kept in step (BR5.6). | NFR7.1 | Query-count test: the team page issues a fixed number of queries per page |
| SC5.2 | Each history write is one insert in the action's transaction; no lock is added by U5 (NFR1.1; BR5.14). The unlocked read of `lead_id` is safe because BR5.12 makes it immutable (BR5.13). | NFR1.1 | Test: the history write adds one row in the same transaction; a refused change to `lead_id` is logged as refused by the trigger |

## Out of scope for U5

- Load, replication and horizontal scaling.
