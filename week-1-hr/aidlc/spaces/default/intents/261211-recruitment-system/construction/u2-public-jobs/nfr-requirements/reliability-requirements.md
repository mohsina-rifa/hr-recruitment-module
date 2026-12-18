# Reliability Requirements — u2-public-jobs

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U2's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (error body, auth, time helpers, locking, logging); only what U2 adds or checks again is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR2.2 | A job closes at exactly 18:00 UTC on its deadline date D (00:00 Dhaka on D+1), with no background job; `now` is passed into every rule | AC2.4.1–AC2.4.4 |
| NFR11.2 | A server failure on a public page shows a plain error page, never a blank page or a stack trace | AC2.1.9 |
| NFR12.6 | The seed adds one job closed by hand and one past its deadline, through the Jobs services, only when no job exists; when any job exists a run adds, changes and deletes no job, so a second run leaves the database unchanged (BR6.1) | Seed tests: first run, second run, database with existing jobs |
