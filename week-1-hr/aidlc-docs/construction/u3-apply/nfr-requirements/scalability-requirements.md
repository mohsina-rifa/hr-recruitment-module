# Scalability Requirements — u3-apply

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U3's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U3 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR7.7 | Apply takes the job row lock first, then inserts the application (lock order job → application), so it cannot slip past a close, reopen or the opening count at the same moment | Concurrency test: apply and close of one job at once |
| NFR7.8 | Two identical applications at the same moment save exactly one; the database constraint `one_application_per_person` on (job, email_key) decides, and the other answers 409 `duplicate_application` | AC3.2.5 |
| NFR7.9 | A lock wait over 5 s or a deadlock answers 409 `try_again`, saves nothing and leaves no file (U1 rule reused) | Shared locking test from U1, plus a file check |
