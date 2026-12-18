# Performance Design — u4-pipeline-screen

BMAD agent: Architect (Winston)

Designs for U4's `performance-requirements.md`. No benchmark applies (NFR9 withdrawn), so this file only states how the list avoids per-row queries.

| NFR | Design |
|---|---|
| NFR9.5 | `applications.selectors.applicant_rows(filters)` uses `select_related("job")` and `only()` for the listed columns. `step_counts(job_id)` is one `values("step").annotate(Count("id"))` query, with missing steps filled as 0 in Python. `allowed_moves` is computed in memory from `step` and `rejected_from`. History uses `select_related("actor")`. A test using Django's query-count assertion shows the same count for 1 and 20 rows. |

**Indexes:**
- U3's index on `(job, created_at)` serves the job filter and the sort;
- a new index on `(step, created_at)` serves the step filter without a job;
- `PipelineEvent` has an index on `(application, created_at, id)` for history paging.
