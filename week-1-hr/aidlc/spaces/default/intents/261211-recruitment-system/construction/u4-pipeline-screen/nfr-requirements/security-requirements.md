# Security Requirements — u4-pipeline-screen

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U4's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U4 reuses U1's shared parts: the error body, CSRF, roles, time helpers, locking and logging. Only what U4 adds or checks again is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR1.9 | A move's fields are checked on the server before any lock. An unknown `to_step`, a missing or non-positive `version`, or a reason over 500 characters answers one 422 naming each bad field. A reason missing for a back, withdraw or undo move answers 422 `reason` after the allowed-move check (BR1.2). | AC4.3.2, AC4.3.4, AC4.4.5, AC4.5.2, AC4.6.2 |
| NFR1.10 | A refused move answers 409 with the one error body plus `current_step` and `allowed_moves`, and never 500 | AC4.6.1, AC4.8.2 |
| NFR5.20 | Every applicants, move, history and CV endpoint, and the applicants page, needs a signed-in recruiter. Not signed in → 401 (the page redirects to sign-in); interviewer → 403; unknown application → 404. | AC4.7.5, AC4.9.2–AC4.9.4 |
| NFR5.21 | A move needs a valid CSRF token; without one it answers 403 `csrf_failed` and changes nothing | API test on moves without a token |
| NFR5.22 | The CV is served only through the recruiter endpoint: as an attachment, with the content type of its checked kind, `X-Content-Type-Options: nosniff` and `Cache-Control: private, no-store`. The original name goes only in `Content-Disposition`, encoded safely (`filename*` UTF-8). The stored name is never shown. The file path is built only from the generated `cv_file` name under `PRIVATE_MEDIA_ROOT/cvs`; a missing file answers 404. | AC4.9.1, AC4.9.5, plus a test with the file removed |
| NFR5.23 | Applicant names and reasons shown on the screen and in history are escaped, both in templates and when Alpine inserts text (text binding only, never HTML) | Test with a name and a reason containing markup |
| NFR6.7 | Moves and CV downloads log only the request id, application id, recruiter id, from and to step and the result code. They never log names, emails, reasons or file names. | Log test on a move and a download |

**Threats considered:**
- an interviewer or an anonymous visitor reading applicants, history or CVs;
- CSRF on moves;
- guessing application ids;
- tampering with history through the API or the model;
- a stale or replayed move;
- markup in names or reasons, which could inject script into the recruiter screen;
- content-type sniffing of a downloaded CV;
- header injection through the original file name;
- personal data leaking into logs.
