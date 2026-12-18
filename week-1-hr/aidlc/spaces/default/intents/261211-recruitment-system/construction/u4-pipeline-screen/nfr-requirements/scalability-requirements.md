# Scalability Requirements — u4-pipeline-screen

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U4's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U4 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR7.10 | A move locks the job row, then the application row (C9 order), and checks the version under the locks. Two moves at the same moment with the same version give exactly one success, exactly one history entry and one 409. | AC4.8.1, AC4.8.3 |
| NFR7.11 | A move sent with an older version answers 409, even if the move itself would be allowed | AC4.8.4 |
| NFR7.12 | A lock wait over 5 s or a deadlock during a move rolls back everything (step, version, history, audit and side effects) and answers 409 `try_again`, reusing the U1 rule | AC4.8.5 |
| NFR8.5 | The applicants list is paged: default 20, at most 100. A `page_size` outside 1–100 answers 422 `page_size`; a page past the end falls back to page 1, as in U2. | AC4.1.8, AC4.1.9, plus a test for a page past the end |
| NFR8.6 | History is paged: default 20, at most 100 entries per page; a `page_size` outside 1–100 answers 422 `page_size` | AC4.7.6, plus a test with page_size 101 |
