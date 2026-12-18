# Observability Design — u6-offers

BMAD agent: Architect (Winston)

Designs the U6 NFR requirements in `../nfr-requirements/` using:
- the functional design (`functional-spec.md` W1–W9);
- `contract-summary.md` (C5, C8, C9);
- the shared U1 parts.

Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR6.13 | Logger `offers.service`. Each method logs one line through the same `log_event(event, result, ids)` pattern as U5, holding `offer_id`, `application_id`, `job_id` and `actor_id` only. The pipeline-withdraw line is written with `transaction.on_commit`. |
| NFR6.14 | `audit.record(actor, action, offer, details)` with these details: `offer.created` gets `salary`, `employment_type` and `snapshot_differs`; `offer.updated` gets the `before` and `after` expiry; `offer.sent` gets `expires_on`; `offer.responded` gets `response`; `offer.expired` gets `{}`; `offer.withdrawn` gets `reason` or `by_pipeline: true`. The audit trail is not a log, so the salary and reason may be stored there (FR7.4). |
