# Scalability and Concurrency Design — u6-offers

BMAD agent: Architect (Winston)

Designs the U6 NFR requirements in `../nfr-requirements/` using:
- the functional design (`functional-spec.md` W1–W9);
- `contract-summary.md` (C5, C8, C9);
- the shared U1 parts.

Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR7.15 | `OfferService` writes run inside `locked()` and first read the offer's application and job ids with an unlocked lookup (`offers.selectors.ids_of(offer_id)`, like U4's `job_id_of`; an unknown id answers 404), then take `jobs.selectors.lock_job(job_id)`, then `applications.selectors.get_for_update(application_id)`, then `offers.selectors.get_for_update(offer_id)`. Before each direct write, the BR5.4 settle step runs as its own `locked()` block in the same order, then commits. `withdraw_open_offer` and `has_accepted_offer` run inside the pipeline's transaction, which already holds the job and application locks, and lock only the offer row. A wait over 5 s raises `TryAgain` (409 `try_again`). |
| NFR7.16 | Send counts `hired_count + reserved_count(now)` while holding the job lock. Two sends on one job are serialised there, so the second sees the first offer as reserved and answers 409. Tested with `send_together` (U4). |
| NFR7.17 | `JobService.edit_job` already takes the job lock and calls `check_openings(new, hired, reserved)`. With the real `reserved_count`, a send and an openings decrease are serialised on the job row. Tested with two threads. |
| NFR7.18 | Create checks for an open offer under the application lock. Under a race the `one_open_offer` partial unique index is the final judge, and the loser answers 409 `open_offer_exists`. Tested with two threads. Because create also holds the job lock, the race test passes on the lock; a separate test inserts a second open offer directly and checks the IntegrityError maps to 409 `open_offer_exists`, so the index is proven too. |
| NFR8.8 | Both lists use `core.pagination.paginate_or_first` with a page size of 1–100. |
