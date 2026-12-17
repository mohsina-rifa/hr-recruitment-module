# Reliability Design — u2-public-jobs

BMAD agent: Architect (Winston)

Designs for the U2 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U2's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the paginator and the JSON logger) and adds only what is listed here.

| Requirement | Design |
|---|---|
| NFR2.2 | `job_is_open(job, now, hired)` in `jobs/rules.py` uses `core.time.deadline_cutoff_utc(job.deadline)`; `now` comes from `now_utc()` in the view and is passed down. Boundary unit tests at 17:59:59 and 18:00:00 UTC on D |
| NFR11.2 | `handler500` renders `500.html` (plain message, no details) for pages; the API keeps U1's JSON 500 body |
| NFR12.6 | `seed_jobs` creates, only when no job exists, one job closed by hand (via `close_job`) and one published job with a past deadline, using the Jobs services and a fixed `now`. The guard is a single `Job.objects.exists()` check before any write, and the seed has no delete or update path, so a second run, or a database seeded by U1, is left untouched (tests compare every job row before and after) |
