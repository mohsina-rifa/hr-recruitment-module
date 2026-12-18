# Performance Requirements — u5-interviews

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U5's `functional-spec.md` and `rules.md`, `contract-summary.md` (C1, C7, C9) and the approved SRS v1.1. Only what U5 adds is listed.

| ID | Requirement | Target | Verified by |
|---|---|---|---|
| NFR9.6 | No response-time or throughput benchmark is set; NFR9 stays withdrawn. As an efficiency check, not a benchmark, both interview lists answer in a fixed number of queries whatever the page size. The application, the job and the interviewer are joined. | A fixed query count for pages of 1 and 20 rows | A query-count test on `GET /interviews` and `GET /my/interviews` |
| NFR9.7 | The clash check uses the C9 named exclusion constraints `no_interviewer_clash` and `no_applicant_clash`. They are backed by GiST indexes on `(interviewer, time range)` and `(applicant_key, time range)` and apply only to Scheduled and Completed interviews. There is no clash scan in Python. | One write statement per booking, with no extra read for clashes | A test that the migration creates both named constraints; a query-count test on a schedule |
