## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/infrastructure-design/infrastructure-specification.md > URLs row | The Offers page is placed at `/recruiter/offers` with the job in the query string. The functional spec (W7 Offers page) says `/recruiter/jobs/{id}/offers`. The infrastructure design changes the page address without noting the change, so the route, the Offers link, the Playwright test and the OpenAPI/page tests could be built on different paths. | Either use `/recruiter/jobs/{id}/offers` in the infrastructure design, or state the change to `/recruiter/offers?job=` explicitly and update the functional spec W7 to match. | New |
| R-02 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/infrastructure-design/infrastructure-specification.md > Seed row | The seed creates and sends an offer for "the seed applicant at Offer". In the real project `seed_pipeline` leaves the seed applicant at Interview (`app/interviews/seed.py` looks for step "interview"), and `app/applications/seed.py` says Offer needs checks that U5 and U6 add. Nothing in the design moves anyone to Offer. As written, `seed_offers` finds no applicant and adds nothing, so the Offers page and letter are empty on a fresh database and the NFR12.21 run-twice test proves nothing. | State how the seed applicant reaches Offer: for example `seed_offers` moves the applicant from Interview to Offer through the pipeline service (they have a Completed interview), before creating the offer. Name the order and keep it idempotent (skip when the applicant is not at Interview or Offer, or already has an offer). Update the summary line it returns. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/infrastructure-design/infrastructure-specification.md > Database row | The `salary >= 0` check has no constraint name, and the migration step does not say whether it is added to `CHECK_FIELDS` in `core/errors.py`. The partial unique name `one_open_offer` is correct and already in `CONSTRAINT_CONFLICTS`. | Give the check a name such as `offer_salary_not_negative` and say whether it joins `CHECK_FIELDS` (field `salary`) or is only a backstop behind validation. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u6-offers/infrastructure-design/infrastructure-specification.md > Templates and static files row | `templates/recruiter/base.html` and `applicants_table.html` are named as changed, but the letter page extends the root `base.html` while its print rules go in `app.css`. The design does not say the `@media print` rules hide the header and nav for both layouts. | Say the print rules and the print block hide the root header and navigation, and that the Playwright print test checks it. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Migration dependency check | `applications/0003_pipeline_event_append_only_trigger` exists; the dependency named in the design is correct. Interviews migration shows the same pattern. | OK. |
| Constraint names | `one_open_offer` is already in `core/errors.py` `CONSTRAINT_CONFLICTS` with code `open_offer_exists`. | OK. |
| Endpoint table check | The seven API paths and the letter path match the functional-spec table. Only the Offers page path differs. | Major finding above. |
| NFR coverage | All 28 NFR ids in traceability.json point at a named test group or a spec section. No dependency is added. | OK. |

### Summary

The design is consistent with U5 and the real project: one migration, no new container or dependency, the existing locking and error mapping. Two gaps should be fixed before build: the Offers page path disagrees with the functional spec, and the seed has no step that puts an applicant at Offer. Neither is blocking by the verdict rules, but both should be resolved.
