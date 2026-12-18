# Scalability Design — u5-interviews

BMAD agent: Architect (Winston)

Designs the U5 NFR requirements in `../nfr-requirements/` using the functional design, `contract-summary.md` (C1, C7, C9) and the shared U1 parts. Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR7.13 | The clash decision is the database constraint, not a read in Python. Two transactions booking the same slot both INSERT, PostgreSQL makes the second wait for the first, and when the first commits the second fails with 23P01. That becomes 409. A `transaction=True` test fires two threads at once. |
| NFR7.14 | `InterviewService.schedule`, `reschedule` and `cancel` run inside `core.locking.locked()`. They call `applications.selectors.get_for_update(application_id)` first and then `Interview.objects.select_for_update().get(pk=...)`. To learn the application id for a reschedule or cancel, they read the interview once without a lock before the locked block. `complete` locks only the interview. A complete that commits just after a move has left Interview is accepted. The move's `cancel_scheduled` locks the interview too, so the two run one after the other: either the interview completes first, and then stays Completed when the move runs, or the move cancels it first, and the complete answers 409. `cancel_scheduled`, called by the pipeline, already runs under the application lock and locks the interviews with `select_for_update`. No interview code locks the job, because no interview rule reads it. A test holds the application row lock from a second connection for more than 5 s and expects 409 `try_again`. |
| NFR8.7 | Both lists use `core.pagination.paginate_or_first`: default 20, at most 100. `page_size` 0 or 101 answers 422 `page_size`, and a page past the end falls back to page 1. A bad `status` or `interviewer` filter answers 422 through the same `Invalid`. |
