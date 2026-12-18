# Performance Requirements — u6-offers

BMAD agent: Architect (Winston)

Derived from:
- `requirements.md` (NFR1–NFR14);
- U6's `functional-spec.md` and `rules.md`;
- `contract-summary.md` (C5, C8, C9);
- the approved SRS v1.1.

Only what U6 adds is listed.

NFR9 sets no benchmark. These targets keep the query count flat.

| ID | Requirement | Verified by |
|---|---|---|
| NFR9.8 | The offers lists (per application and per job) use a fixed number of queries whatever the page size, with related rows fetched together. | Query-count tests with 1 and 20 offers |
| NFR9.9 | `reserved_count` and `hired_count` are each one aggregate query per job. They use the `one_open_offer` partial index and the foreign-key index on `application`; no other index is added. | A query-count test on send |
