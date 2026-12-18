# Reliability Design — u5-interviews

BMAD agent: Architect (Winston)

Designs the U5 NFR requirements in `../nfr-requirements/` using the functional design, `contract-summary.md` (C1, C7, C9) and the shared U1 parts. Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR12.14 | Every `InterviewService` method writes the interview and calls `audit.services.record` inside one `locked()` block, so a failure rolls both back. A reschedule updates the row in place, so on a 409 or 422 the row keeps its old values. Tests: AC5.4.2, AC5.4.4, AC5.4.5. |
| NFR12.15 | The real `cancel_scheduled(application_id, actor, now)` runs in the pipeline's transaction. It locks the Scheduled interviews, sets each to Cancelled, calls `record(actor, "interview.cancelled", interview, {"by_pipeline": True})` and returns the count. Any exception propagates, so the move rolls back. A test patches `record` to raise and checks that the move and the interview are unchanged. |
| NFR12.16 | `Interview.application` and `interviewer` use `on_delete=PROTECT`. No view allows DELETE, which answers 405. |
| NFR12.17 | `interviews.seed.seed_interviews()` is called from the seed command. Its imports sit inside the function (ADR-002). It returns at once if any interview exists. It books through `InterviewService` on Sunday to Thursday dates relative to the seed's fixed now: one Scheduled interview, and one Completed interview whose end has passed. The seed test runs the command twice. |
| NFR2.5 | `starts_at` and `ends_at` are stored as UTC `timestamptz`. The serializers return ISO 8601 UTC. Templates and JS format them with the U4 `dhakaTime` formatter, which adds "(Dhaka time)". The dialogs build the offset `+06:00` from the date and time inputs. |
| NFR3.1 | `interviews.rules.weekend_field(start, end) -> str or None`: `starts_at` if the start's Dhaka weekday is Friday or Saturday; else `ends_at` if `core.time.touches_weekend(start, end)`; else None. It runs only after `ends_at > starts_at` has passed. Unit tests cover AC5.3.1–AC5.3.7, with no database. |
