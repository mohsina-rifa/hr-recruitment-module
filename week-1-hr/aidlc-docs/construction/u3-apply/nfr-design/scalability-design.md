# Scalability Design — u3-apply

BMAD agent: Architect (Winston)

Designs for U3's `scalability-requirements.md`.

| NFR | Design |
|---|---|
| NFR7.7 | `ApplyService.apply` runs inside `with core.locking.locked():` (`transaction.atomic` with `SET LOCAL lock_timeout='5s'`; it takes no argument), and its first statement takes the job row lock with `Job.objects.select_for_update().get(pk=job_id)` through a Jobs selector, as U2's `jobs.services` does; it then reads `hired_count(job_id)` and calls `job_is_open(job, now, hired)`; a concurrency test applies and closes one job at once and checks that either the application exists and the job was open at commit, or the apply got 409 |
| NFR7.8 | `UniqueConstraint(fields=["job", "email_key"], name="one_application_per_person")`; the insert runs in an inner `transaction.atomic()` savepoint and the `IntegrityError` is left to reach `core.errors.to_problem`, whose `CONSTRAINT_CONFLICTS` already maps `one_application_per_person` to 409 `duplicate_application`; the page view uses the same mapping for its message; a two-thread test sends the same application at once and sees one 201 and one 409 |
| NFR7.9 | `core.locking` turns `LockNotAvailable` and deadlocks into 409 `try_again` (U1); the CV cleanup (reliability-design NFR12.8) also runs on that path |
