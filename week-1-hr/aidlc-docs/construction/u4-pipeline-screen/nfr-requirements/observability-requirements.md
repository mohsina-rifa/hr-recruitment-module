# Observability Requirements — u4-pipeline-screen

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U4's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Local run only: logs go to standard output in the U1 JSON format, and there are no dashboards or alerts (team.md, Deployment). Only what U4 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR6.8 | Every move attempt writes one `application.move` log line with the request id, application id, recruiter id, from step, to step and result (`moved`, `conflict`, `stale`, `invalid`, `try_again`, `csrf_failed`) and no personal data. Only requests from a signed-in recruiter reach the move and are logged this way; 401 and 403 answers are logged by U1's request log only, without a recruiter id | Log test for a success and a refusal |
| NFR6.9 | Every CV download writes one `application.cv_download` log line with the request id, application id, recruiter id and result, and no file name | Log test on a download |
| NFR6.10 | A successful move also writes the audit entry `application.moved` with details `{step: {from, to}}` only (no names, emails or reasons), inside the move's transaction | API test reading the audit entry |
