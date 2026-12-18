<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T14:35:36Z — resumed after the first run stopped; kept its steps 1–13 and its code for 14–21 after the offer suite passed (227), and finished steps 14–28 and 26a
- 2026-12-18T14:35:36Z — the failing-first run of the scenario tests was not recorded by the first run; code-summary.md says so and claims no failing count
- 2026-12-18T14:35:36Z — AC6.7.1–AC6.7.3 are one parametrized test whose parameter ids name each criterion; traceability cites the parameter ids

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-18T14:35:36Z — seed salary changed from a fixed 100,000 BDT to the middle of the job's current range; the fixed figure lay outside every range and broke an earlier jobs seed test with 422 salary
- 2026-12-18T14:35:36Z — added parse_filters, filter_select.html, offer_step_actions.html, holdThenFail and a shared seed fixture to bring jscpd from 9 clones to 0
- 2026-12-18T14:35:36Z — focusOffers now waits one animation frame because Alpine's x-show reveals Create offer a frame later; found by the desktop keyboard flow
- 2026-12-18T14:35:36Z — offers.spec.ts books past interviews 3 days apart instead of 2, so a weekend shift never lands two tests on one day

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2026-12-18T14:35:36Z — step 26a ran on the person's own database; the entrypoint's seed counted as run 1 and one manual seed as run 2, so the seed ran exactly twice; run 2 left every count and row fingerprint unchanged

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2026-12-18T14:35:36Z — the first run also edited e2e/tests/interviews.spec.ts, helpers.ts, core/auth.py, interviews/api.py, interviews-panel.js and staff-list.js; without git those edits could not be compared with the committed versions, though the whole suite passes
- 2026-12-18T14:35:36Z — the app container was left running after step 26a; stop it with docker compose stop app if wanted (never down -v)
