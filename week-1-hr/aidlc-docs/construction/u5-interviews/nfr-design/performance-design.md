# Performance Design — u5-interviews

BMAD agent: Architect (Winston)

Designs the U5 NFR requirements in `../nfr-requirements/` using the functional design, `contract-summary.md` (C1, C7, C9) and the shared U1 parts. Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR9.6 | `interviews.selectors.recruiter_list(filters)` and `my_list(interviewer)` use `select_related("application__job", "interviewer")` and no per-row query. The order is a single `order_by` over four annotated keys:
- `is_open`: Case, 0 for Scheduled and 1 otherwise, ascending;
- `open_start`: `starts_at` when Scheduled, else null, ascending with nulls last;
- `closed_start`: `starts_at` when not Scheduled, else null, descending with nulls last;
- `id`, ascending. A query-count test compares pages of 1 and 20 rows. |
| NFR9.7 | `interviews.models` defines `class TsTzRange(Func): function = "TSTZRANGE"; output_field = DateTimeRangeField()`. The model's `Meta.constraints` add `ExclusionConstraint(name="no_interviewer_clash", expressions=[("interviewer", RangeOperators.EQUAL), (TsTzRange("starts_at", "ends_at", RangeBoundary()), RangeOperators.OVERLAPS)], condition=Q(status__in=["scheduled", "completed"]))`, and the same for `applicant_key` as `no_applicant_clash`. `RangeBoundary()` defaults to `[)`. The interviews migration `0001_initial` depends on `("core", "0001_btree_gist")`, so the extension exists first. Each is a GiST index, using `btree_gist` from U1. A schedule is one INSERT and a reschedule one UPDATE, with no read for clashes. Tests check the constraint names in the migration and the query count. |
