# Logical Components — u6-offers

BMAD agent: Architect (Winston)

Designs the U6 NFR requirements in `../nfr-requirements/` using:
- the functional design (`functional-spec.md` W1–W9);
- `contract-summary.md` (C5, C8, C9);
- the shared U1 parts.

Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

The choices in `tech-stack-decisions.md` (NFR4.6, NFR14.6, NFR11.10, NFR11.11, NFR10.6, NFR13.7, NFR3.2) add no dependency. The letter uses the existing font stack in `app.css` (`"Noto Sans", "Noto Sans Bengali"`) and a print stylesheet.

| Component | Area | Holds | NFRs |
|---|---|---|---|
| `offers.models` (Clause, Offer, OfferClause) + migration `0001_initial` | Offers | The tables, the `salary >= 0` check, the `one_open_offer` partial unique index, and PROTECT foreign keys | NFR7.18, NFR9.9 |
| `offers.rules` | Offers | `offer_is_expired`, `clauses_for(type)`, `snapshot_warnings(application, job)` and `salary_in_range` | NFR2.6, NFR3.2 |
| `offers.services.OfferService` | Offers | `create`, `update_expiry`, `send`, `respond`, `withdraw`, `_settle`; the real `withdraw_open_offer` | NFR1.14, NFR7.15–NFR7.17, NFR12.18–NFR12.20, NFR6.13, NFR6.14 |
| `offers.selectors` | Offers | `for_application`, `for_job`, `get_for_update`; the real `reserved_count` and `has_accepted_offer` | NFR9.8, NFR9.9, NFR12.22 |
| `offers.serializers` / `offers.api` | Offers | The request and response shapes and the ten endpoints of the functional-spec table | NFR1.13, NFR5.29, NFR5.30, NFR5.32, NFR8.8 |
| `offers.views` + `templates/recruiter/offers.html` + `templates/offers/letter.html` + `static/js/offers-panel.js` + `static/js/offers-page.js` | RecruiterScreen, Offers | The Offers page, the letter page, and the panel opened from the Applicants page | NFR5.31, NFR11.10, NFR11.11, NFR4.6 |
| `offers.seed` | Offers | The idempotent clause catalogue and sample offer | NFR12.21 |
| `jobs.services`, `applications.services` (U2, U4) | Jobs, Applications | Unchanged code that now gets real counts and offer effects | NFR7.17, NFR12.19 |
| `core.locking`, `core.errors`, `core.auth`, `core.pagination`, `core.time`, `audit.services` | Core, Audit | Reused unchanged | — |

**Failure domains and blast radius:**
- An offer write holds the job row lock for at most 5 s. That blocks only other writes, moves and applications on the same job, and those answer 409 `try_again`.
- A failing settle step stops only the request that triggered it.
- A failed panel request stays inside the panel as a message.
- The letter page has no client-side step that can fail.
