# Performance Design — u2-public-jobs

BMAD agent: Architect (Winston)

Designs for the U2 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U2's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the paginator and the JSON logger) and adds only what is listed here.

| Requirement | Design |
|---|---|
| NFR9.2 | No benchmark (withdrawn). No cache; queries kept index-friendly |
| NFR8.3 | U1's shared paginator (default 20, maximum 100, 422 `page_size` / `page`) on `/api/v1/public/jobs` and the `/` page |
| NFR8.4 | `public_jobs(now)` filters `status = published` and `deadline >= dhaka_date(now)` in SQL (equivalent to now < 18:00 UTC on D), then keeps `hired < openings` through one annotated subquery from `applications.selectors.hired_count_subquery()` (0 until U4). Paging and the total count run on that one queryset. A query-count test asserts a fixed number of queries per list request. One composite index on `(status, deadline, published_at)` serves the filter and the `-published_at` ordering together |
