# Security Design — u4-pipeline-screen

BMAD agent: Architect (Winston)

Designs for U4's `security-requirements.md`, following U4's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U4 reuses these U1 parts:
- `core/auth.py`: `IsRecruiter`, `RoleBeforeCsrf` and `staff_page_required`;
- `core/errors.py`: `Invalid`, `Conflict`, `NotFound`, `TryAgain` and `to_problem`;
- `core/locking.py`;
- the JSON logger.

| NFR | Design |
|---|---|
| NFR1.9 | `MoveSerializer` checks `to_step` (one of the seven steps), `version` (an integer ≥ 1) and `reason` (NFC-normalised, trimmed, at most 500 characters). It raises one `Invalid` with every bad field before `PipelineService.move` takes a lock. The required-reason check is inside `move`, after the allowed-move check, and raises `Invalid(reason)`. `move` also NFC-normalises and trims `reason` itself, so callers that skip the serializer, such as the seed, store the same form. |
| NFR1.10 | `MoveRefused(Conflict)` carries `current_step` and `allowed_moves` (a list of `{to_step, kind, reason_required}`). `Conflict` already carries `extra`, and `to_problem` already passes it into the body, so `MoveRefused(current_step=..., allowed_moves=...)` needs no change to `to_problem`. A `reason` attribute (`conflict`, `stale` or `gate`) tells the log the cause. The stale-version and gate refusals use the same class, with their own message. |
| NFR5.20 | All five API views use `IsRecruiter` (U1): not signed in → 401, interviewer → 403. The move view uses `RoleBeforeCsrf`, so an interviewer without a token gets 403 `forbidden`, not `csrf_failed`. `get_object_or_404` handles unknown ids. The page uses `staff_page_required("recruiter")`. |
| NFR5.21 | `RoleBeforeCsrf` puts `CsrfChecked` after the role check on `POST /moves`. The dialog sends `X-CSRFToken` through `api.js`. |
| NFR5.22 | `ApplicationCvView` resolves `cv_storage().path(application.cv_file)`, where `cv_file` is the generated name saved by U3, never input from the request. It answers 404 when the file is missing. Otherwise it returns `FileResponse(as_attachment=True, filename=cv_original_name)`, which writes an ASCII fallback plus a UTF-8 `filename*`. The content type is `application/pdf` or the DOCX type, chosen from `cv_type`, and the view sets `Cache-Control: private, no-store` and `X-Content-Type-Options: nosniff`. |
| NFR5.23 | Templates use autoescaping only (no `safe` filter). The Alpine component shows names, job titles and reasons with `x-text` only, never `x-html`. |
| NFR6.7 | The move and download log calls pass only ids, steps and the result code (see `observability-design.md`). Serializer error bodies name fields but never echo their values. |

**History cannot be tampered with:**
- the history view allows only `GET` (405 for any other method);
- `PipelineEvent` follows `AuditEntry`: `save()` refuses an existing row and `delete()` refuses always, with `AppendOnlyError`; a PostgreSQL trigger (migration `0003`) refuses every row UPDATE and DELETE, so raw SQL cannot change history;
- its manager's queryset also refuses `update()` and `delete()`, so a bulk change cannot bypass the model (AC4.7.4).
