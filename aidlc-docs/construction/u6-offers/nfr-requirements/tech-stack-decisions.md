# Tech Stack Decisions — u6-offers

BMAD agent: Architect (Winston)

Derived from:
- `requirements.md` (NFR1–NFR14);
- U6's `functional-spec.md` and `rules.md`;
- `contract-summary.md` (C5, C8, C9);
- the approved SRS v1.1.

Only what U6 adds is listed.

U6 adds no new dependency.

| ID | Area | Choice | Why |
|---|---|---|---|
| NFR4.6 | Bangla letter | The letter page uses the Bangla-capable font U1 already ships, with a print stylesheet that hides navigation. Clause text and names are NFC-normalised and shown unchanged. | AC6.8.1–AC6.8.3; `test_nfr4_6_the_letter_shows_nfc_normalised_bangla_text_and_links_the_bangla_font` |
| NFR14.6 | Input limits | Withdraw reason: required, at most 500 characters. Salary: an integer of at least 0, inside the job's range. Clause title: at most 200 characters (seeded). | BR8.2, BR1.3; `test_br8_2_a_reason_of_500_characters_is_accepted_and_501_is_refused` and a blank-reason test |
| NFR11.10 | Offers screens | The offers panel and the Offers page are server-rendered with their first page in the HTML, plus Alpine.js (the vendored CSP build) for dialogs and paging, as in U4 and U5. They show loading, empty and error states in words. The snapshot warning is written in words, not shown by colour alone. | AC6.1.7–AC6.1.10, AC6.2.5 |
| NFR11.11 | Letter page | The letter is complete in the HTML as it arrives, with no loading step. The salary is shown in BDT and the expiry date in Dhaka. It is readable at 360 px. | AC6.8.4, AC6.8.8 |
| NFR10.6 | API contract | The offer and clause endpoints are added to the committed `openapi.yaml` and checked by the U1 test. | AC1.1.5 |
| NFR13.7 | Quality | The same tools and limits as U1. | NFR13 |
| NFR3.2 | Working days | No U6 rule counts working days. The expiry date may fall on a Friday or Saturday. | NFR3; `test_nfr3_2_an_offer_expiring_on_a_friday_is_sent_and_expires_at_00_00_dhaka_on_saturday` |
