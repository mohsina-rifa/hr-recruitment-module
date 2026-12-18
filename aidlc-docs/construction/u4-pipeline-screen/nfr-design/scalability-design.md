# Scalability Design — u4-pipeline-screen

BMAD agent: Architect (Winston)

Designs for U4's `scalability-requirements.md`. One app process and one PostgreSQL run locally; correctness under simultaneous requests comes from row locks, not from scaling out.

| NFR | Design |
|---|---|
| NFR7.10 | `PipelineService.move` runs `with locked():` (U1: transaction plus the 5 s `lock_timeout`). Inside it, it calls `jobs.selectors.lock_job(app.job_id)`, then `applications.selectors.get_for_update(application_id)` (`select_for_update`), and only then reads `version`. `get_for_update` uses no `select_related`, so it locks only the application row and never the job row a second time. The job id is read before the locks with a plain query; it never changes. |
| NFR7.11 | The version comparison is the first check after the locks. `MoveRefused` carries the fresh step and allowed moves. |
| NFR7.12 | `locked()` turns a lock-timeout or deadlock `DatabaseError` (`is_lock_failure`) into `TryAgain`, which answers 409 `try_again`. The whole `with` block rolls back. A test holds the application row lock from a second connection for more than 5 s, as U3's real lock-wait test does. |
| NFR8.5 | The list uses `core.pagination.paginate` (max 100). An out-of-range `page_size` raises `Invalid(page_size)`, and the API lets it propagate as 422 (AC4.1.8). A new shared helper `core.pagination.paginate_or_first(queryset, params)` calls `paginate`. Only when the page number is past the end does it repeat with page 1. `Invalid` for `page_size` or a bad `page` value is never swallowed. U2's `_staff_jobs_page` keeps its own behaviour and may call the helper only where that behaviour is unchanged. |
| NFR8.6 | History uses the same `paginate`, ordered `created_at, id`. |

**Concurrency test:** two threads with separate connections send the same move with the same version, synchronised by a barrier. Exactly one answer is 200, the other is 409, and the database holds exactly one `PipelineEvent` for the application.
