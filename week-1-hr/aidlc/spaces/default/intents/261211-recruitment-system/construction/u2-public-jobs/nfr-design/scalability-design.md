# Scalability Design — u2-public-jobs

BMAD agent: Architect (Winston)

Designs for the U2 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U2's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the paginator and the JSON logger) and adds only what is listed here.

| Requirement | Design |
|---|---|
| NFR7.4 | `close_job` and `reopen_job` run inside `core.locking.locked(job_id)`: `transaction.atomic`, `SET LOCAL lock_timeout='5s'`, `SELECT ... FOR UPDATE` on the job row first. A concurrency test runs close and reopen on one job at once and checks one consistent final state |
| NFR7.5 | Under the same lock, `reopen_job` calls `hired_count(job_id)` and `reserved_count(job_id, now)` from their owning areas (0 until U4 and U6). The U2 unit test patches both selectors to return set values (for example hired 1, openings 1) and expects 422 `openings`; the named test AC2.5.3 runs in u6-offers with real hiring |
| NFR7.6 | U1's `locked()` maps 40P01 and 55P03 to 409 `try_again`; reused unchanged |
