# Performance Requirements — u3-apply

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U3's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U3 adds is listed.

| ID | Requirement | Target | Verified by |
|---|---|---|---|
| NFR9.3 | No response-time or throughput benchmark for apply | None set (NFR9 withdrawn by approved decision) | — |
| NFR9.4 | The upload is streamed to a temporary file once it passes Django's in-memory upload threshold (2.5 MB), never held whole in memory, and the CV is read at most once for size and once for its type check | A 5 MB upload is handled as a temporary file, not in memory | Test asserting a 5 MB upload arrives as a temporary-file upload (AC3.3.6 shows it is accepted) |
