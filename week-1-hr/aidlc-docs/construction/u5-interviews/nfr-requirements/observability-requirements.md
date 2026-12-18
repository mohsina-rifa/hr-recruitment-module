# Observability Requirements — u5-interviews

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U5's `functional-spec.md` and `rules.md`, `contract-summary.md` (C1, C7, C9) and the approved SRS v1.1. Only what U5 adds is listed. Logs go to standard output in the U1 JSON format. There are no dashboards or alerts, because the system runs locally only (team.md, Deployment).

| ID | Requirement | Verified by |
|---|---|---|
| NFR6.11 | Every schedule, reschedule, cancel and complete attempt writes one `interview.<action>` log line. It holds the request id, interview id, application id, actor id and result (`ok`, `clash`, `conflict`, `invalid`, `try_again`, `csrf_failed`). It holds no names, emails, notes or reasons. Refusals before the service (401, 403, 404) are logged only by the U1 request log, not as `interview.<action>`. | A log test per action |
| NFR6.12 | Every successful change writes an audit entry inside its transaction: `interview.scheduled`, `interview.rescheduled` (old and new values), `interview.cancelled` (with the reason when given, and whether the pipeline did it) or `interview.completed`. The details hold no applicant email or phone. | AC5.4.1, AC5.4.7, AC5.6.3 |
