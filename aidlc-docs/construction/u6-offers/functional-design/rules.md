# Business Rules — u6-offers

BMAD agent: Architect (Winston)

Dates are Dhaka calendar dates. "Cutoff" means `deadline_cutoff_utc(expires_on)`: 18:00 UTC on `expires_on`, which is 00:00 Dhaka on the next day. Every rule that depends on time takes `now` as an argument (contract C5).

```yaml
rules:
  - id: BR1.1
    statement: "Only a signed-in recruiter works with offers and letters."
    category: authorization
    applies_to: "every offers endpoint, the Offers page, the offers panel, the letter page"
    trigger: "any request"
    logic: "IF not signed in THEN 401 (a page redirects to sign-in); IF an interviewer THEN 403; IF a write has no valid CSRF token THEN 403 csrf_failed; the role is checked before CSRF"
    violation: "401, 403 or a redirect"
    source: [FR7.3, NFR8]
  - id: BR1.2
    statement: "An offer is created only for an application at step Offer."
    category: constraint
    applies_to: "create"
    trigger: "POST /applications/{id}/offers"
    logic: "Lock the job, then the application. IF the application is missing THEN 404. IF its step is not offer THEN 409 conflict"
    violation: "409"
    source: [FR6.2]
  - id: BR1.3
    statement: "The offer salary is entered by the recruiter and must lie inside the job's current range."
    category: validation
    applies_to: "OfferRequest.salary"
    trigger: "create"
    logic: "IF salary is missing, not an integer, or outside salary_min..salary_max of the job now THEN 422 naming salary"
    violation: "422 salary"
    source: [FR6.2]
  - id: BR1.4
    statement: "The offer takes the job's current employment type, and its letter copies the common clauses and that type's clauses only, in catalogue order."
    category: calculation
    applies_to: "create"
    trigger: "create"
    logic: "clauses_for(type) = common clauses by position, then that type's clauses by position; each is copied into an OfferClause"
    violation: "none"
    source: [FR6.1, FR6.2]
  - id: BR1.5
    statement: "A letter never changes after the offer is created."
    category: constraint
    applies_to: "OfferClause"
    trigger: "any later catalogue change"
    logic: "The letter is built only from the offer's own OfferClauses, never from the live catalogue"
    violation: "none"
    source: [FR6.1]
  - id: BR2.1
    statement: "A difference between the job's current terms and the application's snapshot is flagged, named in words, and shown again before sending."
    category: policy
    applies_to: "create, the send step, the panel"
    trigger: "create"
    logic: "IF the job's current salary_min/salary_max differ from the snapshot THEN warn naming both ranges; IF the type differs THEN warn naming both types; store snapshot_differs; the warning lists the differences in words, never by colour alone"
    violation: "none (a warning, not a refusal)"
    source: [FR6.3, FR1.6]
  - id: BR3.1
    statement: "Only a Draft's expiry date can change; salary and type never change."
    category: constraint
    applies_to: "PATCH /offers/{id}"
    trigger: "edit"
    logic: "IF the offer is not draft THEN 409; IF the body holds any field but expires_on THEN 422 naming it; expires_on may be null while Draft"
    violation: "409 or 422"
    source: [FR6.4, FR6.5]
  - id: BR3.2
    statement: "An offer is sent only from Draft, with an expiry date not before today in Dhaka."
    category: validation
    applies_to: "POST /offers/{id}/send"
    trigger: "send"
    logic: "IF not draft THEN 409; IF expires_on is missing or before dhaka_date(now) THEN 422 naming expires_on, and it stays Draft"
    violation: "409 or 422"
    source: [FR6.4, FR6.5]
  - id: BR3.3
    statement: "Sending never exceeds the job's openings."
    category: constraint
    applies_to: "send"
    trigger: "send"
    logic: "Under the job row lock: IF openings_left(openings, hired_count, reserved_count(now)) < 1 THEN 409 conflict with the message 'No opening left on this job' and it stays Draft"
    violation: "409"
    source: [FR6.6]
  - id: BR4.1
    statement: "A response is recorded only for a Sent offer before its cutoff."
    category: constraint
    applies_to: "POST /offers/{id}/response"
    trigger: "respond"
    logic: "IF response is not accepted or declined THEN 422 naming response; settle expiry first (BR5.4, committed on its own); IF status is not sent (including just stored expired) THEN 409 conflict with a message saying the offer is expired or not sent"
    violation: "409 or 422"
    source: [FR6.4, FR6.5]
  - id: BR4.2
    statement: "Declined releases the opening; Accepted keeps it."
    category: calculation
    applies_to: "respond"
    trigger: "respond"
    logic: "accepted: status accepted, keeps its reservation, never expires; declined: status declined, final, reserves nothing"
    violation: "none"
    source: [FR6.5, FR6.6]
  - id: BR5.1
    statement: "A Sent offer is Expired from its cutoff, on every read, with no background job."
    category: calculation
    applies_to: "every read, respond, reserved_count"
    trigger: "read"
    logic: "offer_is_expired(offer, now) = status is sent AND now >= cutoff; read views show expired; a write that finds it expired stores status expired"
    violation: "none"
    source: [FR6.5]
  - id: BR5.4
    statement: "Before any offer write, Sent offers of the application past their cutoff are stored as Expired in their own committed transaction."
    category: policy
    applies_to: "create, send, respond, withdraw, withdraw_open_offer"
    trigger: "any offer write"
    logic: "In a first locked() transaction (job, application, then offers): for each Sent offer with now >= cutoff, store expired and audit offer.expired; commit. Then run the requested write in a second transaction, so a later 409 never rolls back the stored expiry. Inside a pipeline move the settle step is part of the move's transaction, because the move does not answer 409 for it; inside the seed's single atomic block it also runs without a separate commit"
    violation: "none"
    source: [FR6.5, FR6.7]
  - id: BR5.2
    statement: "Reserved openings follow the SRS v1.1 rule."
    category: calculation
    applies_to: "reserved_count(job_id, now)"
    trigger: "send, hire, openings edit, reopen, job_is_open"
    logic: "count Sent offers with now < cutoff plus Accepted offers whose application is not Hired; Draft, Declined, Expired and Withdrawn count 0"
    violation: "none"
    source: [FR6.6]
  - id: BR5.3
    statement: "Lowering a job's openings below hired plus reserved is refused."
    category: constraint
    applies_to: "JobService.edit"
    trigger: "edit openings"
    logic: "Under the job row lock: IF new openings < hired_count + reserved_count(now) THEN 422 naming openings and nothing changes"
    violation: "422 openings"
    source: [FR6.6, FR1.3]
  - id: BR6.1
    statement: "One open offer per application."
    category: constraint
    applies_to: "create"
    trigger: "create"
    logic: "Settle expiry first (BR5.4), so a Sent offer past its cutoff no longer counts as open; IF a draft, sent or accepted offer exists THEN 409 open_offer_exists (already mapped from the one_open_offer constraint in core.errors); the constraint is the final judge under a race"
    violation: "409 open_offer_exists"
    source: [FR6.7]
  - id: BR7.1
    statement: "Offer to Hired needs an Accepted offer."
    category: constraint
    applies_to: "pipeline move to hired"
    trigger: "move"
    logic: "has_accepted_offer(application_id) replaces the U4 stub; IF false THEN 409 explaining why; when hired the Accepted offer stops counting as reserved, so the applicant counts once"
    violation: "409"
    source: [FR4.5, FR6.6]
  - id: BR7.2
    statement: "A job closes itself when hired reaches openings, and cannot be reopened while full."
    category: policy
    applies_to: "hire, reopen, apply"
    trigger: "hire or reopen"
    logic: "job_is_open uses the real hired_count and reserved_count; IF hired = openings after a hire THEN the job reads Closed and new applications answer 409; reopening a full job answers 422 naming openings"
    violation: "409 or 422"
    source: [FR1.3, FR1.7]
  - id: BR8.1
    statement: "Leaving Offer to Rejected, Withdrawn or Interview withdraws the open offer in the same transaction."
    category: policy
    applies_to: "withdraw_open_offer(application_id, actor, now)"
    trigger: "pipeline move"
    logic: "Under the job and application locks the pipeline already holds, lock the open offer, set withdrawn with withdrawn_at, audit offer.withdrawn with by_pipeline; any error rolls the move back; undoing a rejection does not restore it"
    violation: "the move fails as a whole"
    source: [FR4.6, FR4.10]
  - id: BR8.2
    statement: "A recruiter can withdraw a Draft, Sent or Accepted offer directly, with a required reason."
    category: validation
    applies_to: "POST /offers/{id}/withdraw"
    trigger: "withdraw"
    logic: "IF reason is blank or over 500 characters THEN 422 naming reason; settle expiry first (BR5.4), so a Sent offer past its cutoff becomes Expired; IF status is not draft, sent or accepted THEN 409 conflict; ELSE withdrawn, its opening is free, and the reason goes to the audit entry"
    violation: "409 or 422"
    source: [FR6.4, FR6.6]
  - id: BR9.1
    statement: "Every offer change is audited with who and when."
    category: policy
    applies_to: "create, expiry change, send, respond, withdraw"
    trigger: "each write"
    logic: "audit.record with ids, statuses and dates only; logs hold ids and results only, never names, salaries or reasons"
    violation: "the write rolls back if the audit entry fails"
    source: [FR7.4, NFR6]
  - id: BR9.2
    statement: "Lists are paged, at most 100 per page."
    category: validation
    applies_to: "GET /applications/{id}/offers, the job offers list"
    trigger: "list"
    logic: "IF page_size is outside 1..100 THEN 422 naming page_size"
    violation: "422"
    source: [NFR9]
  - id: BR9.3
    statement: "The letter page is server-rendered and printable, with the Bangla-capable font."
    category: policy
    applies_to: "/offers/{id}/letter"
    trigger: "open"
    logic: "the whole letter is in the HTML as it arrives; the print style hides navigation; it shows the applicant's name, salary in BDT, type, expiry in Dhaka and clauses in order; IF the offer is missing THEN the 404 page"
    violation: "404 page"
    source: [FR6.8, NFR4, NFR11]
  - id: BR9.5
    statement: "The offers panel and Offers page always show a state in words: loading, empty, 'no offers yet' with Create at step Offer, or a plain error."
    category: policy
    applies_to: "the offers panel, the Offers page"
    trigger: "open or load"
    logic: "IF the list is loading THEN 'Loading offers'; IF empty THEN the empty message (with Create when the applicant is at Offer); IF the load fails THEN a plain error message, never a blank panel"
    violation: "none"
    source: [FR6.2, NFR11]
  - id: BR9.4
    statement: "The seed adds the clause catalogue and a sample offer through the Offers services, once."
    category: policy
    applies_to: "the seed command"
    trigger: "seed"
    logic: "IF the catalogue is empty THEN add common, permanent and contract clauses in Bangla and English; IF the seed applicant at Offer has no offer THEN create and send one through OfferService; a second run changes nothing"
    violation: "none"
    source: [FR1.1]
```

## Summary

| Group | Rules | Covers |
|---|---|---|
| Access | BR1.1 | recruiter only, role before CSRF |
| Create | BR1.2–BR1.5 | step Offer, salary in range, clauses by type, frozen letter |
| Warning | BR2.1 | snapshot difference in words |
| Send | BR3.1–BR3.3 | Draft edits, expiry date, opening limit |
| Response | BR4.1–BR4.2 | before cutoff, Declined frees |
| Counts | BR5.1–BR5.4 | expiry on read and settled before writes, reservation rule, openings edit |
| One open | BR6.1 | `one_open_offer` |
| Hire | BR7.1–BR7.2 | Accepted gate, job closes when full |
| Withdraw | BR8.1–BR8.2 | automatic and direct |
| Records | BR9.1–BR9.5 | audit, paging, letter, seed, panel states |
