# Observability Design — u4-pipeline-screen

BMAD agent: Architect (Winston)

Designs for U4's `observability-requirements.md`. U1's JSON logger writes to standard output with a request id on every line; there are no dashboards or alerts.

| NFR | Design |
|---|---|
| NFR6.8 | The move view logs `application.move` once per request on the `applications.pipeline` logger. The extra fields are `application_id`, `recruiter_id`, `from_step`, `to_step` and `result`. The result is mapped from the outcome: success `moved`; `MoveRefused` with reason `conflict` or `gate` → `conflict`; with reason `stale` → `stale`; `Invalid` or DRF `ValidationError` → `invalid`; `TryAgain` → `try_again`; `NotFound` → `not_found`. `to_step` is logged only when it is one of the seven steps. A CSRF refusal after the role check is logged as `csrf_failed` by overriding `check_permissions` in the move view, as U3's `ApplyView` does. A 401 or 403 never reaches the view and appears only in U1's request log. |
| NFR6.9 | The CV view logs `application.cv_download` with `application_id`, `recruiter_id` and `result` (`sent` or `missing`). |
| NFR6.10 | `audit.services.record(actor, "application.moved", application, {"step": {"from": ..., "to": ...}})` runs inside the move's transaction. The reason, names and emails are not in the details. |

**Log test:** `caplog` checks that the move and download lines carry the fields above, and that none of the line's values equals the applicant's name, email, reason or original file name.
