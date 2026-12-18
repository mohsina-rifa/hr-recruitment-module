# Observability Design — u2-public-jobs

BMAD agent: Architect (Winston)

Designs for the U2 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U2's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the paginator and the JSON logger) and adds only what is listed here.

| Requirement | Design |
|---|---|
| NFR6.4 | Close and reopen log `job.closed` / `job.reopened` events with request id, job id and result code; the public list logs nothing about the query string |
| NFR1.6 | Public API errors go through U1's exception handler, so every 4xx/5xx carries a stable `code` |
