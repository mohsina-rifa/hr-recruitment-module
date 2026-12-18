# Performance Requirements — u4-pipeline-screen

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U4's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U4 adds is listed.

| ID | Requirement | Target | Verified by |
|---|---|---|---|
| NFR9.5 | No response-time or throughput benchmark is set (NFR9 stays withdrawn). As an efficiency check, not a benchmark, the applicants list answers in a fixed number of queries, whatever the page size: the jobs are joined, the counts come from one grouped query, and the allowed moves are computed in memory. | Query count does not grow with page size (no N+1) | Test asserting the same query count for 1 and 20 rows |
