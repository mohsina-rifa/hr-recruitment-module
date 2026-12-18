## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-15
**Iteration:** 2
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/contract-design/contract-summary.md > C5 Opening counts (`reserved_count(job_id, now)`) | The contract gives `reserved_count` a `now` parameter. `unit-of-work.md` (U1 and U6) and `components.md` name it `reserved_count(job_id)`. The extra parameter is needed to count Sent offers out at the cutoff, but the other documents still show the old signature. | Add a note in C5 that the signature with `now` is the one U1 creates, and that it supersedes `reserved_count(job_id)` in the Unit and Component text. | Resolved (reviewer) |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/contract-design/contract-summary.md > C4 failure (`Conflict(job_closed)`) and C2 errors mapping | `job_closed` is given as an error code, but the approved SRS mapping gives `conflict` for a closed job. The C2 mapping also leaves out the SRS codes for named constraints and the 405, 415, 503 and 500 rows. | Use the SRS code `conflict` for a closed job, or record `job_closed` as a detail field. Add the SRS code for each named constraint, or point to the SRS mapping table as the source. | Resolved (reviewer) |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/contract-design/contract-summary.md > C2 (`deadline_cutoff`, `dhaka_date`) and C4 (`openings_left`) | The SRS names `deadline_cutoff_utc(d)` in core/time and lists `openings_left` under the offers component. The contract renames the first and places `openings_left` in Jobs rules. `dhaka_date` is not in the SRS. | Use the SRS names, or add one line saying the contract names are the ones to implement. State that `openings_left` lives in Jobs. | Resolved (reviewer) |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/contract-design/contract-summary.md > C2 functions (`deadline_cutoff_utc`) and C4 rules | The SRS lists `deadline_cutoff_utc` under Jobs Key interfaces, but defines it in `core/time.py` (Time Handling) and says offers use it too. Placing it in core.time with Jobs and Offers as callers is consistent with the SRS. The SRS core component list, however, does not name it. | Optional. Add a one-line note in C2 that the SRS core list omits it but Time Handling defines it there. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/contract-design/contract-summary.md > C6 (`ApplyService apply(job_id, full_name, email, cv, now)`) and C7 (`touches_weekend`) | The SRS apply sequence shows `apply(job_id, name, email, cv)` with no `now`, and the SRS puts `touches_weekend` in `core/time.py`. The contract adds `now` to `apply` and lists `touches_weekend` under Interviews rules. Both are consistent with the "services pass now" rule, but they are small differences from the SRS text. | Optional. State that `apply` takes `now` as in `PipelineService.move`, and say whether `touches_weekend` lives in core.time or Interviews. | New |

> R-01 Reviewer note: C5 now gives `reserved_count(job_id, now)`. `unit-of-work.md` (U1 and U6), `components.md` and `decisions.md` use the same signature. `now` is passed in, as SRS Time Handling requires.

> R-02 Reviewer note: The `job_closed` code is gone; a closed job answers 409 `conflict`. The C2 mapping now matches the SRS Error Handling Mapping row by row: 422, 401, 403 with `csrf_failed`, 404, 409 `conflict`, the four named-constraint codes, other constraints, `try_again`, ParseError, 405, 415, 503 and 500.

> R-03 Reviewer note: `deadline_cutoff_utc` and `dhaka_date` use the SRS names and sit in core.time. `openings_left` is owned by Offers, as the SRS Components section says, and is used by OfferService and JobService.

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual diff of C2 mapping against SRS Error Handling > Mapping | All 13 rows match in status and code. | Pass |
| grep of `reserved_count` in `unit-of-work.md`, `unit-of-work-dependency.md`, `components.md`, `decisions.md` | All use `reserved_count(job_id, now)`. | Pass |
| `PipelineService.move` signature against SRS Backend Architecture | Matches: `application_id, actor, now, to_step, reason, version`. | Pass |

### Summary

All three prior Minor findings are fixed against the SRS, and the Unit and Component documents now agree on `reserved_count(job_id, now)`. Two remaining Minor notes are about placement wording only, and the scope has not grown.
