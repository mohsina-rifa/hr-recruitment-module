<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T04:30:00Z — U4 adds temporary has_completed_interview, has_accepted_offer (false), cancel_scheduled (0) and withdraw_open_offer (false) in the Interviews and Offers areas, following U1's R-02 pattern for the opening counts, so Interview → Offer and Offer → Hired answer 409 until U5 and U6.
- 2026-12-18T04:30:00Z — the reason-required check (422) runs after the allowed-move check (409), because the move's kind depends on the current step read under the lock.
- 2026-12-18T04:30:00Z — added BR4.6 for the screen states so the UI criteria trace to a rule; the traceability check needs a BR target for a service Unit.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
