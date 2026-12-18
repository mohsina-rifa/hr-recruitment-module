# Reliability Design — u4-pipeline-screen

BMAD agent: Architect (Winston)

Designs for U4's `reliability-requirements.md`. Local run only; no failover or backup design applies (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR12.11 | Everything a move writes happens inside the one `locked()` transaction: the application update, the `PipelineEvent`, `audit.services.record(...)` and the side-effect calls (`interviews.services.cancel_scheduled`, `offers.services.withdraw_open_offer`). Every refusal is raised before the first write. A test patches `withdraw_open_offer` to raise and checks that step, version, history and audit are unchanged. |
| NFR12.12 | `PipelineEvent.application` and `actor` use `on_delete=PROTECT`, so a cascade cannot delete history. `PipelineEvent.save()` and `delete()` raise `AppendOnlyError` for an existing row; a custom queryset's `update()` and `delete()` raise it too. Migration `0003` adds a PostgreSQL `BEFORE UPDATE OR DELETE` trigger, so raw SQL is refused as well (SRS: hard rules live in the database, not only in code). TRUNCATE is an accepted gap: no endpoint or service issues it, and only the test database reset uses it. The history view declares only `get`. Tests cover each refusal and a 405 for PUT, PATCH and DELETE. |
| NFR12.13 | `applications.seed.seed_pipeline(recruiter, now)` returns at once when `PipelineEvent.objects.exists()`. Otherwise it calls `PipelineService.move` for chosen seeded applications. Because of the temporary gates, it reaches only Screening, Interview, Rejected and Withdrawn, never Offer or Hired. It runs from the seed command after `seed_applications`. |
| NFR2.4 | `move` takes `now` from the caller (the view passes `core.time.now_utc()`) and stores it. The API returns ISO 8601 UTC, and the page and Alpine show Dhaka time with the U1 Dhaka formatting helper (`core.time` on the server, the existing `api.js` date formatter on the client). |

**Temporary checks (BR5.1):**
- U4 adds `app/interviews/` (`apps.py`, `selectors.py`, `services.py`, no models) to `INSTALLED_APPS` and creates `app/offers/services.py`;
- the four functions answer `False`, `0`, `False` and `False`, each with a comment naming U5 or U6;
- `interviews` is added to `AREAS` in the ADR-002 import-cycle test;
- the pipeline imports them inside function bodies of `PipelineService` only, never at module level, as ADR-002 requires.

**hired_count:** `applications.selectors.hired_count(job_id)` now counts `step = hired`. `hired_count_subquery()` becomes the matching correlated count wrapped in `Coalesce(..., 0)`, so a job with no hires still counts 0 and stays in `public_jobs`. A test keeps the two in agreement.
