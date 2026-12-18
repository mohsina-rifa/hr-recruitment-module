# Scalability Requirements — u2-public-jobs

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U2's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (error body, auth, time helpers, locking, logging); only what U2 adds or checks again is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR7.4 | Close and reopen take the job row lock first (lock order job → application → interview/offer) | Concurrency test: close and reopen of one job at once leave one consistent state |
| NFR7.5 | Reopen's openings check reads hired and reserved under the same lock, so a simultaneous offer cannot slip past the new limit | AC2.5.3 in U6; U2 unit test with injected counts |
| NFR7.6 | A lock wait over 5 s or a deadlock answers 409 `try_again` and changes nothing (U1 rule reused) | Shared locking test from U1 |

Load: a single company's job board; one server and one PostgreSQL instance, as in the SRS. No caching layer.
