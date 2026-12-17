# NFR Design — Questions (u1-foundation)

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

### Question 1: Resilience approach
A. No circuit breakers or retries: one process and one database; a deadlock or lock timeout rolls back and answers 409 try_again; the person retries
X. Other (please specify)

[Answer]: A — SRS Lock Order; contract-summary.md ownership rules

### Question 2: Caching
A. None: no performance target (NFR9 withdrawn); paging bounds every list
X. Other (please specify)

[Answer]: A — NFR9, NFR8

### Question 3: Observability depth
A. Structured log lines with a request id and error codes, no personal data; the health endpoint; no metrics stack, tracing or alerting (local only)
X. Other (please specify)

[Answer]: A — team.md Deployment; NFR6
