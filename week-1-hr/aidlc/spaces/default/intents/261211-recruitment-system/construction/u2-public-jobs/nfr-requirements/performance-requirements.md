# Performance Requirements — u2-public-jobs

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U2's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (error body, auth, time helpers, locking, logging); only what U2 adds or checks again is listed.

| ID | Requirement | Target | Verified by |
|---|---|---|---|
| NFR9.2 | No response-time or throughput benchmark | None set (NFR9 withdrawn by approved decision) | — |
| NFR8.3 | The public list never returns unbounded rows | Default page size 20, maximum 100; larger answers 422 `page_size` | AC2.1.2, AC2.1.3 |
| NFR8.4 | The open-job filter runs in the database before paging, with one grouped hired count, never job by job | Query count per list request does not grow with the number of jobs | Query-count test on the public list |
