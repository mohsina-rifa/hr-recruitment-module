## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 2
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/functional-design/rules.md > BR4.1 and functional-spec.md > W4 | A response after the cutoff is meant to "mark it expired" (and audit `offer.expired`) and then answer 409. Everything runs inside one `locked()` transaction, so raising the 409 rolls back the Expired write and its audit entry. The design promises a stored state that can never be saved. | Say which it is. Either the 409 path stores nothing (read views already show Expired through BR5.1, and `offer.expired` is not audited there), or the Expired write is committed in its own transaction before the 409 is raised. Say the same in W4 and BR5.1 ("a write that finds it expired stores status expired"). | Resolved (reviewer) |
| R-02 | Major | rules.md > BR6.1, BR1.2 and entities.md > Offer entity_constraints (one_open_offer) | A Sent offer past its cutoff reads as Expired but stays `sent` in the table until some write stores it. The `one_open_offer` constraint and the BR6.1 check both count `sent`, so creating a new offer for that applicant answers 409 `open_offer_exists` even though the old offer is Expired (AC6.5.3, AC6.7.4 spirit). No rule stores the expiry before the check. | Add a step to create (W1, BR6.1): under the locks, find the applicant's Sent offer past its cutoff and store it Expired, with audit, before checking for an open offer. Say how withdraw (BR8.2) and the pipeline withdrawal (BR8.1) treat a Sent offer past its cutoff. Add a test for the create-after-expiry case. | Resolved (reviewer) |
| R-03 | Major | rules.md > BR3.3 and BR4.1; functional-spec.md > W1, W3, W4 | The design names error codes `no_opening_left` and `offer_expired`. `core.errors` has no such codes: `Conflict` has the fixed code `conflict`, and the only offer code is `open_offer_exists`, from the `one_open_offer` constraint mapping. Contract C8 says "no opening left or expired offer on accept → 409 conflict". A developer would invent codes that the error handler cannot produce and the tests and OpenAPI would not expect. | Use `409 conflict` with a clear message for both cases, as C8 says, and keep the reason in the message and `extra`. Or, if distinct codes are wanted, list the change to `core.errors` and the contract as a separate decision. | Resolved (reviewer) |
| R-04 | Major | functional-spec.md (no endpoint section) versus contract-summary.md > x-units u6-offers | There is no API specification: no method, path, request or response shape, no status codes per endpoint, and no shape for warnings or letter clauses. The design adds `GET /jobs/{id}/offers` (the Offers page list) and the contract's `/clauses` is not mentioned. The contract lists `/applications/{id}/offers`, `/offers/{id}`, send, response, withdraw, letter and `/clauses`, but not `/jobs/{id}/offers`. entities.md says no endpoint exists for clauses. The OpenAPI document must match every endpoint. | Add an endpoint table to the functional spec: method, path, role, body, response fields (including the warnings list and letter clauses), and each status code. Settle `/jobs/{id}/offers` and `/clauses` with the contract, and either amend the contract or drop the endpoint. Say that GET `/offers/{id}` applies expiry on read. | Resolved (reviewer) |
| R-05 | Minor | rules.md > BR1.3 and functional-design-questions.md > Q5 versus requirements.md > FR6.2 and stories.md > AC6.1.1 | FR6.2 and AC6.1.1 say the offer takes the job's current salary. Q5 A changes this to a recruiter-entered salary inside the range. The traceability file maps AC6.1.1 to BR1.3 as covered without recording the difference. | Record the change from FR6.2 and AC6.1.1 (Q5 A) in the functional spec and the traceability notes, and add a story or acceptance-criteria note, so tests are named after the real behaviour. | Resolved (reviewer) |
| R-06 | Minor | traceability.json > AC6.1.7, AC6.1.9 and AC6.1.10 (target BR9.2) | These panel states (empty, "no offers yet" with Create, a plain error message) are mapped to the paging rule BR9.2. No rule covers them. W7 mentions them only in prose. | Map them to a rule or to a W7 UI requirement of their own, so code generation and the tests have a clear source. | Resolved (reviewer) |
| R-07 | Minor | rules.md > BR5.2 and BR7.1 | The rule counts "Accepted offers whose application is not Hired", but nothing says how `reserved_count` handles an Accepted offer whose application was Rejected or Withdrawn through a path that skips BR8.1, or the order in which a hire and the reservation drop happen in the same transaction. The first is covered by BR8.1; the second is not tested. | Add a unit-test note for hired plus reserved never exceeding openings after a hire (AC6.9.3) and state that the reservation query joins on the application step. | Resolved (reviewer) |
| R-08 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/functional-design/functional-spec.md > W7 Offers page, and rules.md > BR9.2 | W7 still names `GET /jobs/{id}/offers?status=&page=&page_size=`, but the Endpoints table has `GET /offers?job=&status=`. The two disagree about the Offers page's endpoint. | Change W7 and the BR9.2 wording to `GET /offers?job={id}&status=`. | New |
| R-09 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/functional-design/functional-spec.md > W1 to W5, and rules.md > BR5.4 | BR5.4 needs a separate committed transaction, but W1 to W5 list no settle step, and the seed (W9) runs inside one atomic block, where a separate commit is not possible. | Add the settle step to W1, W3 and W5, and say what BR5.4 does inside the seed's single transaction. | New |
| R-10 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/functional-design/rules.md > BR8.2 | A direct withdrawal of a Sent offer past its cutoff is settled to Expired first and then answers 409. The rule does not say this is intended. | State it in BR8.2, or let withdraw fall through. | New |

> R-01 Reviewer note: BR5.4 settles expiry in its own committed transaction before the write. W4 and BR4.1 now answer 409 `conflict` after the expiry is stored, so the 409 no longer rolls it back.

> R-02 Reviewer note: BR6.1 runs BR5.4 first, so a Sent offer past its cutoff no longer counts as open and does not block a new offer.

> R-03 Reviewer note: Only existing `core.errors` codes are used: `conflict` with a message, `open_offer_exists`, `validation_error`, `not_found` and `try_again`. This matches C8.

> R-04 Reviewer note: The Endpoints table gives paths, bodies, successes, refusals and answer fields. `GET /offers?job=&status=` is recorded as a contract addition and `GET /clauses` as read-only.

> R-05 Reviewer note: The Q5 decision is recorded in the spec and in the AC6.1.1 traceability note.

> R-06 Reviewer note: BR9.5 is added, and AC6.1.7, AC6.1.9 and AC6.1.10 map to it.

> R-07 Reviewer note: The AC6.9.3 test note is added under W1.

### Validation Tool Results

| Tool | Result | Interpretation |
| --- | --- | --- |
| traceability.json check (python) | 142 upstream ids, 142 coverage rows; the AC6.1.1 note and the BR9.5 and BR5.4 mappings are present | Complete. |
| Lock order job, application, offer | Matches C9 and the existing pipeline | Sound. |

### Summary

All four Major and three Minor findings from iteration 1 are fixed. Three small consistency gaps remain, none of them blocking, so the design is READY for code generation.
