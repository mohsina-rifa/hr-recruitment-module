# Security Design — u6-offers

BMAD agent: Architect (Winston)

Designs the U6 NFR requirements in `../nfr-requirements/` using:
- the functional design (`functional-spec.md` W1–W9);
- `contract-summary.md` (C5, C8, C9);
- the shared U1 parts.

Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR5.29 | The read views (`ApplicationOfferListView` GET, `OfferListView`, `OfferDetailView` GET, `ClauseListView`) use `[IsRecruiter]` with `SessionAuth`. The letter page and the Offers page use `staff_page_required(RECRUITER)`, which redirects to sign-in when signed out and answers 403 for an interviewer. An unknown offer raises `NotFound` (404). The letter view renders the project's 404 page. |
| NFR5.30 | The write views (create, PATCH, send, response, withdraw) use the `core.auth.RoleBeforeCsrf` mixin (`csrf_after_role = True`, `[IsRecruiter, CsrfChecked]`), so they answer 401, then 403, then `csrf_failed` before any service call. The view logs `csrf_failed` as U4 and U5 do. |
| NFR5.31 | Templates rely on Django auto-escaping, with no `safe` filter. `offers-panel.js` and `offers-page.js` set text with Alpine `x-text` only. Clause bodies keep their line breaks through the `linebreaksbr` filter, which escapes first. A test uses markup in a clause body and in a reason. |
| NFR5.32 | `ClauseListView` allows GET only. POST, PATCH and DELETE answer 405 from DRF. |
| NFR1.13 | `OfferCreateSerializer` takes `salary` (an integer ≥ 0) and an optional `expires_on` (ISO date). The range check against the job runs in the service under the job lock (BR1.3), and `Invalid("salary", ...)` answers 422. `OfferUpdateSerializer` refuses any field except `expires_on` with `Invalid(<field>)`. `ResponseSerializer` takes a `response` choice. `WithdrawSerializer.reason` is 1–500 characters after NFC and trimming. Send answers `Invalid("expires_on")`, 422, when the date is missing or before `dhaka_date(now)` (BR3.2). The list filters validate `job`, `status` and `page_size`. |
| NFR1.14 | The service raises `Conflict(message)` for a wrong step, a wrong status, no opening left and an expired offer. The `one_open_offer` IntegrityError maps through the existing `CONSTRAINT_CONFLICTS` to 409 `open_offer_exists`. Nothing is caught as a bare exception. |
