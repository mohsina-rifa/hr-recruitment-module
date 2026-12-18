# Scalability Design — u1-foundation

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

| Requirement | Design |
|---|---|
| NFR7.1 | `JobService` opens a transaction and takes `SELECT … FOR UPDATE` on the job row before publishing or changing openings; the lock order is always job → application → interview/offer |
| NFR7.2 | Each service write opens `transaction.atomic()` and, as its first statement inside it, runs `SET LOCAL lock_timeout = '5s'`; the lock order is checked by the concurrency tests in `app/jobs/tests/test_concurrency.py` (two threads with separate connections); the exception handler maps deadlock (40P01) and lock timeout (55P03) to 409 `try_again`; nothing retries automatically |
| NFR7.3 | PostgreSQL 17 with `btree_gist` enabled in the first migration so later exclusion constraints work |
| NFR7.3 | PostgreSQL 17 with `btree_gist` enabled in the first migration (see the NFR7.3 row above); named constraints map to 409 codes |
| NFR8.2 | Shared paginator (see performance-design.md) on every staff list |

**Scaling:** one Gunicorn container with stateless workers and sessions in the database. No horizontal scaling is designed, because the system runs locally only.
