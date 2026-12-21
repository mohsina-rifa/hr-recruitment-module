# Scalability Requirements: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `requirements.md` (C1, NFR1.1, NFR7.1), `unit-of-work.md` (U4). NFR1.1 (concurrency) does not apply to the read: U4 writes nothing, and the Done, Cancel and Reschedule actions reuse the U3 locks (BR3.12).

## Position

The SRS sets no volume target. U4 adds no growth target.

## Requirements for U4

| ID | Requirement | Source | Test |
|---|---|---|---|
| SC4.1 | Each group is a bounded query (limit 50), so one request does not grow with the number of follow-ups. The Dhaka day is applied as a UTC range in the query, so only the page is loaded, not every row. | NFR7.1; BR4.2 | Query-count test: one page loads at most 50 rows per group |

## Out of scope for U4

- Load, replication and horizontal scaling.
