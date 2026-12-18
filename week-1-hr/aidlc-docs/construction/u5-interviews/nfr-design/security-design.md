# Security Design — u5-interviews

BMAD agent: Architect (Winston)

Designs the U5 NFR requirements in `../nfr-requirements/` using the functional design, `contract-summary.md` (C1, C7, C9) and the shared U1 parts. Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

| NFR | Design |
|---|---|
| NFR5.24 | The recruiter views (`InterviewListCreateView`, `InterviewDetailView` (PATCH), `InterviewCancelView`, `InterviewerListView`) use the existing `core.auth.RoleBeforeCsrf` mixin (`csrf_after_role = True`, `permission_classes = [IsRecruiter, CsrfChecked]`) with `SessionAuth`. Read-only views use `[IsRecruiter]`. Not signed in answers 401, and the wrong role 403. An unknown id answers `NotFound`, which is 404. The Interviews page uses `staff_page_required(RECRUITER)`, which redirects to sign-in when signed out. |
| NFR5.25 | The interviewer views (`MyInterviewListView`, `MyInterviewDetailView`) use `[IsInterviewer]`. `MyInterviewCompleteView` sets `csrf_after_role = True` and `permission_classes = [IsInterviewer, CsrfChecked]`, so it answers in the same order as the recruiter writes: 401, then 403 for the wrong role, then 403 `csrf_failed`. Tests cover that order. Every lookup goes through `selectors.mine(interviewer).get(pk=...)`, so another interviewer's interview raises `NotFound` (404), exactly as a missing one does. The My interviews page uses `staff_page_required(INTERVIEWER)`. |
| NFR5.26 | Writes keep DRF's session CSRF check through `CsrfChecked`. A missing token answers 403 `csrf_failed` before any service call, and the view logs `csrf_failed` (as U4 does). |
| NFR5.27 | `InterviewerSerializer` has fields `id` and `name` only. `InterviewSerializer` exposes the applicant's `name` and the job `title` from the application, and never `email`, `email_key`, `phone` or `applicant_key`. A test asserts the exact field set. |
| NFR5.28 | Templates rely on Django auto-escaping. `interviews-panel.js` and `my-interviews.js` set text only with Alpine `x-text`, never `x-html`. A test uses a note and a reason containing `<script>`. |
| NFR1.11 | `ScheduleSerializer` and `RescheduleSerializer` (partial; an empty body raises `Invalid(non_field_errors)`) parse ISO 8601 datetimes with an offset. A naive datetime is refused with 422 on that field. `CancelSerializer.reason` allows at most 500 characters, and `CompleteSerializer.note` 1–1,000 (after NFC and trimming). The field checks finish before any lock. For a reschedule, the stored values are merged in before BR1.4 and BR1.5. |
| NFR1.12 | `InterviewService` raises `Conflict` (409 `conflict`) for a wrong step or for a status other than Scheduled. A clash surfaces as an `IntegrityError` that `to_problem` already maps to 409 `interviewer_clash` or `applicant_clash`, so there is no 500. |
