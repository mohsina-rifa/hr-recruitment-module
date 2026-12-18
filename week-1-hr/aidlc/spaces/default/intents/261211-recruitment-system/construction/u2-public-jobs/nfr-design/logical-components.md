# Logical Components — u2-public-jobs

BMAD agent: Architect (Winston)

Designs for the U2 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U2's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the paginator and the JSON logger) and adds only what is listed here.

| Component | Role | Failure domain | NFR patterns applied |
|---|---|---|---|
| `jobs.rules` | `job_is_open`, `closed_reason`, reopen checks; pure, no database | none | `now` passed in |
| `jobs.selectors` | `public_jobs(now)`, `get_public_job(id)`, department and location choices | read only | Open filter in SQL before paging |
| `jobs.filters` | `PublicJobFilter` for keyword, department, location, type, salary | read only | Bound parameters, wildcard escaping, NFC |
| `jobs.services` | `close_job`, `reopen_job` | One transaction under the job row lock | Lock order, audit in the same transaction |
| `jobs.public_views` | `/` list page, `/jobs/{id}` page, 404 and 500 pages | per request | Server-rendered, works without JavaScript |
| `jobs.api` | `/api/v1/public/jobs`, `/api/v1/public/jobs/{id}`, `/api/v1/jobs/{id}/close`, `/api/v1/jobs/{id}/reopen` | per request | Shared error body, role checks |
| `applications.selectors` | `hired_count` and `hired_count_subquery` (0 until U4) | — | Owned by Applications |

The blast radius stays a single request: each write is one transaction under one job lock.
