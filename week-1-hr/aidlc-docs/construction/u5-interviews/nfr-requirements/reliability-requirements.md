# Reliability Requirements — u5-interviews

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U5's `functional-spec.md` and `rules.md`, `contract-summary.md` (C1, C7, C9) and the approved SRS v1.1. Only what U5 adds is listed. The system runs locally only, so no uptime target applies (team.md, Deployment).

| ID | Requirement | Verified by |
|---|---|---|
| NFR12.14 | Each interview change and its audit entry commit together or not at all. A failed reschedule leaves the old times and interviewer. | AC5.4.2, AC5.4.4, AC5.4.5 |
| NFR12.15 | The interviews a move cancels are cancelled in the move's own transaction. If a cancellation fails, the move fails too, and nothing changes. | AC4.3.6, AC5.6.3, plus a rollback test |
| NFR12.16 | Completed and cancelled interviews are never deleted. Foreign keys protect them, and no endpoint deletes one. | A test that deleting the application is refused |
| NFR12.17 | The seed adds interviews only when no interview exists yet, so a second run changes nothing. | A seed test run twice |
| NFR2.5 | Interview times are entered in Dhaka time, stored in UTC and returned as ISO 8601 UTC. The screens show them in Dhaka time with "(Dhaka time)". | AC5.1.1, AC5.5.1 |
| NFR3.1 | Friday and Saturday in Dhaka are the weekend, a working-day rule listed here with the other time rules. An interview touching them answers 422: naming `starts_at` when the start falls on a Friday or Saturday, otherwise `ends_at`. The range is half-open, so Thursday 23:00 to Friday 00:00 is accepted. The check uses the shared `core.time.touches_weekend` and runs after the end-after-start check. | AC5.3.1–AC5.3.7 |
