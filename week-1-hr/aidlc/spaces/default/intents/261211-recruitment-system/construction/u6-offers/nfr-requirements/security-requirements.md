# Security Requirements — u6-offers

BMAD agent: Architect (Winston)

Derived from:
- `requirements.md` (NFR1–NFR14);
- U6's `functional-spec.md` and `rules.md`;
- `contract-summary.md` (C5, C8, C9);
- the approved SRS v1.1.

Only what U6 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR5.29 | Every offers endpoint, `/clauses`, the Offers page and the letter page need a signed-in recruiter. Not signed in answers 401, and pages redirect to sign-in. An interviewer answers 403. An unknown offer answers 404, and the letter page shows the 404 page. | AC6.1.6, AC6.8.5–AC6.8.7; plus a 401 test on every offers endpoint |
| NFR5.30 | Create, the expiry change, send, response and withdraw each need a valid CSRF token, checked after the role. Without one they answer 403 `csrf_failed` and change nothing. | An API test per write without a token |
| NFR5.31 | Names, clause text and reasons shown on the panel, the Offers page and the letter are escaped (template escaping and `x-text`), never inserted as HTML. | A test with a clause and a reason containing markup |
| NFR5.32 | Clauses are read-only over the API. No endpoint creates, edits or deletes a clause. | A test that POST, PATCH and DELETE on `/clauses` answer 405 |
| NFR1.13 | Fields are checked on the server: `salary` (an integer inside the job's current range), `expires_on` (ISO date), `response` (accepted or declined), `reason`, `job`, `status` and `page_size`. A PATCH carrying any field except `expires_on` answers 422 naming it. | AC6.3.1, AC6.4.5; `test_br1_3_a_salary_outside_the_jobs_current_range_answers_422_naming_salary` (one below `salary_min`, one above `salary_max`); `test_br3_1_a_patch_with_any_field_but_expires_on_answers_422_naming_it` |
| NFR1.14 | A wrong step, a wrong status, no opening left, or an offer past its cutoff answers 409 `conflict` with a message saying why. A second open offer answers 409 `open_offer_exists`. None of these ever answers 500. | AC6.1.4, AC6.3.3, AC6.6.1, AC6.5.2, AC6.7.1 |
