# Scalability and Concurrency Requirements — u6-offers

BMAD agent: Architect (Winston)

Derived from:
- `requirements.md` (NFR1–NFR14);
- U6's `functional-spec.md` and `rules.md`;
- `contract-summary.md` (C5, C8, C9);
- the approved SRS v1.1.

Only what U6 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR7.15 | Create, the expiry change, send, response and withdraw lock the job row, then the application row, then the offer row (C9). The pipeline already holds the job and application locks when it calls `withdraw_open_offer` and `has_accepted_offer`. A lock wait over 5 s answers 409 `try_again` and changes nothing. | A test that holds the job lock for more than 5 s during a send |
| NFR7.16 | Two sends at the same moment for one remaining opening: exactly one is Sent, and the other answers 409 and stays Draft. | AC6.6.3 (a two-thread test) |
| NFR7.17 | A send and an openings decrease at the same moment never leave hired plus reserved above openings. | AC6.6.7 (a two-thread test) |
| NFR7.18 | Two creates for one application at the same moment leave exactly one Draft. The other answers 409 `open_offer_exists`. | AC6.7.5 (a two-thread test) |
| NFR8.8 | Both offers lists are paged with `page_size` from 1 to 100. Outside that range answers 422 naming `page_size`. | AC6.7.6 |
