# Performance Design — u6-offers

BMAD agent: Architect (Winston)

Designs the U6 NFR requirements in `../nfr-requirements/` using:
- the functional design (`functional-spec.md` W1–W9);
- `contract-summary.md` (C5, C8, C9);
- the shared U1 parts.

Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR9.8 | `offers.selectors.for_application(id)` and `for_job(job_id, status)` use `select_related("application", "application__job")` and `prefetch_related("clauses")` in position order. The Expired view is computed in Python from `now`, with no extra query. Tests assert equal query counts for 1 and 20 offers. |
| NFR9.9 | `reserved_count(job_id, now)` is one `COUNT` over offers joined to the application: `status = sent AND expires_on >= dhaka_date(now)` (the same as `now < cutoff`), or `status = accepted AND application.step <> hired`. It uses the foreign-key index on `application`. No index claim is made beyond that, since NFR9 sets no benchmark; the query-count test is the check. `hired_count` is U4's existing single query. |
