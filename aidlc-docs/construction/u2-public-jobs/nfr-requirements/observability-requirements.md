# Observability Requirements — u2-public-jobs

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U2's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (error body, auth, time helpers, locking, logging); only what U2 adds or checks again is listed.

| ID | Requirement |
|---|---|
| NFR6.4 | Close and reopen log the request id, job id and result code only; search requests log no keyword or filter values |
| NFR1.6 | Public 4xx and 5xx API answers use the shared error body with a stable `code` |
