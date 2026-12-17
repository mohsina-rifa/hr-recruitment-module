# Performance Requirements — u1-foundation

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

| ID | Requirement | Target | Verified by |
|---|---|---|---|
| NFR9.1 | No response-time or throughput benchmark | None set (NFR9 withdrawn by approved decision) | — |
| NFR8.1 | Lists never return unbounded rows | Default page size 20, maximum 100; larger answers 422 `page_size` | AC1.4.14, AC1.4.15 |
