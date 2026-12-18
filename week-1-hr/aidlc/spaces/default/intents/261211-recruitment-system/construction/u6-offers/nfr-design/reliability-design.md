# Reliability Design — u6-offers

BMAD agent: Architect (Winston)

Designs the U6 NFR requirements in `../nfr-requirements/` using:
- the functional design (`functional-spec.md` W1–W9);
- `contract-summary.md` (C5, C8, C9);
- the shared U1 parts.

Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR12.18 | Each `OfferService` method writes the row and calls `audit.record` inside one `locked()` block. An exception rolls back both. Tested by patching `audit.record` to raise. |
| NFR12.19 | `withdraw_open_offer` runs in the pipeline's `transaction.atomic`. Its errors propagate, so the move rolls back (AC6.10.6). |
| NFR12.20 | `OfferService._settle(application_id, actor, now)` runs first in its own `locked()` block. It locks the job, then the application, then that application's Sent offers past their cutoff, stores them as expired, audits `offer.expired`, and commits. Only then does the requested write start its own block. Public `OfferService` methods always call `_settle` (its own block). `withdraw_open_offer` and the seed call `_settle_in_place`. When an outer `atomic` already exists (the seed, or a test under the `db` fixture), `_settle`'s block is only a savepoint, which is harmless because nothing in those callers answers 409 after it. The NFR12.20 test uses `django_db(transaction=True)`, so the commit is real and the Expired row is read back after the 409. |
| NFR12.21 | `offers.seed.seed_offers(recruiter, now)` is called from the seed command's atomic block after `seed_interviews`. It adds clauses only when none exist. When no offer exists, it moves the seed applicant at Interview who has a Completed interview to Offer through `PipelineService`, then creates and sends one offer through `OfferService`, with an expiry 14 days ahead. |
| NFR12.22 | The U1 stubs `reserved_count`, `has_accepted_offer` and `withdraw_open_offer` are replaced. A test creates real offers and checks both counts, and `test_pipeline_service` drops its remaining stub check. |
| NFR2.6 | `offers.rules.offer_is_expired(offer, now)` = `offer.status == sent and now >= deadline_cutoff_utc(offer.expires_on)`. The send check uses `expires_on < dhaka_date(now)`. Both use `core.time` only. |
