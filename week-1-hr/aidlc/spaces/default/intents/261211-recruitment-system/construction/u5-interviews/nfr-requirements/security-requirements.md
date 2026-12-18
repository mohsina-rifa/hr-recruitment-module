# Security Requirements — u5-interviews

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U5's `functional-spec.md` and `rules.md`, `contract-summary.md` (C1, C7, C9) and the approved SRS v1.1. Only what U5 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR5.24 | Every `/interviews` endpoint, `/users?role=interviewer` and the Interviews page need a signed-in recruiter. Not signed in answers 401, and the page redirects to sign-in. An interviewer answers 403. An unknown interview answers 404. | AC5.1.5, AC5.4.9; plus API tests that every `/interviews` endpoint and `/users` answer 401 when signed out, an unknown interview answers 404, and the Interviews page redirects to sign-in when signed out |
| NFR5.25 | Every `/my/interviews` endpoint and the My interviews page need a signed-in interviewer. A recruiter answers 403. Another interviewer's interview answers 404, exactly as a missing one does, so its existence never leaks. | AC5.5.2, plus a test that a recruiter gets 403 |
| NFR5.26 | Schedule, reschedule, cancel and complete each need a valid CSRF token. Without one they answer 403 `csrf_failed` and change nothing. | An API test per write without a token |
| NFR5.27 | The interviewer list returns only id and name, never email (BR1.6). An interview answer shows the applicant's name and job, never their email or phone. | An API test on the response fields |
| NFR5.28 | Names, notes and reasons shown on the screens are escaped, in templates and in Alpine text bindings, never inserted as HTML. | A test with a note and a reason containing markup |
| NFR1.11 | Fields are checked on the server: interviewer, `starts_at`, `ends_at` (ISO 8601 with offset), `reason` and `note`. A bad value answers 422 naming the field. A reschedule body that changes nothing answers 422. | AC5.1.3, AC5.1.4, AC5.4.8, AC5.5.5 |
| NFR1.12 | A clash, a wrong step or a status that is not Scheduled answers 409 with the one error body (`interviewer_clash`, `applicant_clash` or `conflict`), never 500. | AC5.2.2, AC5.1.2, AC5.4.10 |
