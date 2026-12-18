## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/nfr-design/scalability-design.md > NFR7.15 | The design takes the job lock with `jobs.selectors.get_for_update(job_id)`. No such function exists. The real job-lock function is `jobs.selectors.lock_job` (app/jobs/selectors.py), and `applications.selectors.get_for_update` is the real application lock. | Name `jobs.selectors.lock_job` in the NFR7.15 row. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/nfr-design/scalability-design.md > NFR7.15 and reliability-design.md > NFR12.20 | The endpoints that start from an offer id (PATCH, send, response, withdraw) must lock the job first, then the application. The design does not say how they find those two ids before any lock is held. U4 does this with the unlocked read `job_id_of`, and the offer's application and job never change. Without this, a developer could lock the offer row first and break the job, application, offer order. | Say that the service reads `offer.application_id` and the job id with an unlocked read, the way `job_id_of` does. Then it locks job, application, offer in that order and re-checks the status under the locks. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/nfr-design/reliability-design.md > NFR12.20 | The `_settle` step is described as "committed on its own", and `_settle_in_place` is used in the seed. The design does not say how a public `OfferService` method knows which one to use. When `locked()` runs inside an outer `atomic` block (the seed, or a test wrapped in a transaction by the `db` fixture), it is only a savepoint. Nothing is committed, and the AC6.5.2 claim that the Expired status survives the 409 cannot hold there. | Say how the choice is made, for example `_settle` takes an `in_place` flag or the seed passes it. Say that the NFR12.20 test must use a real-commit database fixture (`django_db(transaction=True)`) so the stored Expired survives the 409. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/nfr-design/security-design.md > NFR1.13 / NFR1.14 | BR3.2 answers a missing or past `expires_on` at send with 422 naming `expires_on`. Neither row lists this. NFR1.14 lists only 409 causes, and NFR1.13 mentions only `salary` for 422. The separate 422 check in reliability-design.md NFR2.6 covers only the date comparison. | Add to NFR1.13 that the service raises `Invalid("expires_on", ...)` at send when the date is missing or before `dhaka_date(now)`, and that `Invalid("reason")` comes from the serializer. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/nfr-design/scalability-design.md > NFR7.18; performance-design.md > NFR9.9 | NFR7.18 says the `one_open_offer` index judges a create race. Create already holds the job lock first, so two creates cannot interleave, and the two-thread test will pass on the lock alone. The NFR9.9 claim that `reserved_count` "uses the foreign-key index and the `one_open_offer` partial index" is also unchecked. | Say that the lock serialises creates and the index is only a backstop, which is tested with a direct insert. Say that the index use is to be confirmed with `EXPLAIN` or dropped from the claim. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Name check against app/core, app/jobs, app/applications, app/interviews, app/offers | `lock_job` is real, but `jobs.selectors.get_for_update` is not. `applications.selectors.get_for_update`, `locked`, `paginate_or_first`, `RoleBeforeCsrf`, `staff_page_required`, the `one_open_offer` mapping in `CONSTRAINT_CONFLICTS`, `deadline_cutoff_utc`, `dhaka_date`, `audit.record`, `committed_openings` and `check_openings` all exist. `offers.*` are stubs to be replaced. | One wrong name (first finding). The rest resolve or are clearly new. |
| Lock order | The design takes job, then application, then offer. This matches `core/locking.py`, `PipelineService._move` and the `_check_gate` and `_run_side_effects` hooks. | Sound; the pipeline already holds the job and application locks when it calls `withdraw_open_offer` and `has_accepted_offer`. |
| `reserved_count` equivalence | `deadline_cutoff_utc(d)` is 00:00 Dhaka on `d`+1. `now < cutoff` is the same as `dhaka_date(now) <= d`, which is `expires_on >= dhaka_date(now)`. | Correct. The send check `expires_on < dhaka_date(now)` is the matching complement. |
| Error mapping | `Conflict`, `Invalid`, `NotFound` and `TryAgain` exist. `one_open_offer` is already mapped to 409 `open_offer_exists`. | Fits `core.errors`; the 422 `expires_on` gap is in the fourth finding. |
| Scope creep | No new dependency, no job scheduler and no extra endpoints. | None found. |

### Summary

The design is implementable from the real code. The lock order, the `reserved_count` date comparison and the error mapping all check out against the repository. I found five Minor gaps and no Critical or Major findings. They are one wrong function name, how offer-id endpoints find their locks, how the settle step commits (separately or in place), the send 422 mapping, and an unverified index claim.
