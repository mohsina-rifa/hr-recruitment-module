# NFR Requirements — Questions (u1-foundation)

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

### Question 1: Performance targets
A. None. NFR9 is withdrawn (approved), so U1 sets no response-time benchmark; paging caps list size at 100
X. Other (please specify)

[Answer]: A — requirements.md NFR9, NFR8

### Question 2: Availability and recovery
A. Local only, no uptime target: one-command start, health endpoint, the database on a named volume, rollback by reverting to the previous commit
X. Other (please specify)

[Answer]: A — team.md Deployment; SRS Deployment

### Question 3: Security baseline
A. Session sign-in with CSRF on every write, a slow adaptive password hash, ORM-parameterised queries, escaped HTML output, role and scope checks on the server, secrets only from environment variables, no personal data in logs
X. Other (please specify)

[Answer]: A — NFR5, NFR6; SRS Security

### Question 4: Concurrency
A. Publish and openings edits lock the job row first; lock_timeout of 5 s; a deadlock or timeout answers 409 try_again with no automatic retry
X. Other (please specify)

[Answer]: A — NFR7; SRS Lock Order
