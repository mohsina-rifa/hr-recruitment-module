# Reliability Requirements — u6-offers

BMAD agent: Architect (Winston)

Derived from:
- `requirements.md` (NFR1–NFR14);
- U6's `functional-spec.md` and `rules.md`;
- `contract-summary.md` (C5, C8, C9);
- the approved SRS v1.1.

Only what U6 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR12.18 | Each offer write and its audit entry are one transaction. A failing audit write leaves nothing changed. | A service test with a failing `audit.record` |
| NFR12.19 | A pipeline move and its automatic withdrawal are one transaction. If either fails, neither is saved. | AC6.10.6 |
| NFR12.20 | Storing the expiry of a Sent offer past its cutoff is committed on its own, before a write that may answer 409, so the stored Expired status survives the refusal (BR5.4). | AC6.5.2: after the 409, the offer reads Expired from the table |
| NFR12.21 | The seed adds the clause catalogue and one sample offer once, through OfferService. A second run changes nothing. | AC1.1.2 |
| NFR12.22 | After U6 no zero-count stub remains. `hired_count` and `reserved_count` reflect real data, and `has_accepted_offer` and `withdraw_open_offer` are real. | A test that both counts reflect real offers; AC4.6.6 |
| NFR2.6 | `expires_on` is a Dhaka date. The cutoff is `deadline_cutoff_utc(expires_on)` (18:00 UTC on that date). "Today" is `dhaka_date(now)`. Every rule takes `now` as an argument. | AC6.3.1, AC6.3.2, AC6.5.1, AC6.5.2 |
