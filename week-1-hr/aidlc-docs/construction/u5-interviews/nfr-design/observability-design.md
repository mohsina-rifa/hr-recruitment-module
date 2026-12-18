# Observability Design — u5-interviews

BMAD agent: Architect (Winston)

Designs the U5 NFR requirements in `../nfr-requirements/` using the functional design, `contract-summary.md` (C1, C7, C9) and the shared U1 parts. Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR6.11 | The logger `interviews.service` writes `interview.schedule`, `interview.reschedule`, `interview.cancel` and `interview.complete`, one per service call. The fields are `request_id` (from the U1 middleware), `interview_id`, `application_id`, `actor_id` and `result`. `result` comes from the outcome: `ok`, then `clash` (IntegrityError on a named constraint), `conflict`, `invalid`, `try_again`, and `csrf_failed`, logged by the view. The U1 logging filter strips personal data, and a log test asserts the exact keys. |
| NFR6.12 | The audit actions are `interview.scheduled` `{starts_at, ends_at, interviewer_id}`, `interview.rescheduled` `{before: {starts_at, ends_at, interviewer_id}, after: {same}}`, holding ids and times only, because `record` strips only top-level personal keys, `interview.cancelled` `{reason?, by_pipeline}` and `interview.completed` `{}`. The note stays on the interview and is not copied into the audit. No email or phone ever appears in the details. |
