# Security Requirements — u1-foundation

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

| ID | Requirement | Verified by |
|---|---|---|
| NFR1.1 | Every input is validated on the server; failures answer 422 `validation_error` naming each field | AC1.4.2–AC1.4.6, AC1.4.10–AC1.4.12 |
| NFR1.2 | One error body for 401, 403, 404, 409, 422, 500; never a stack trace; 500 carries a request id | AC1.3.1, AC1.3.5 |
| NFR5.1 | Passwords stored only as a slow adaptive hash | AC1.2.8 |
| NFR5.2 | Database access only through the ORM's parameterised queries; no string-built SQL | Code review, lint |
| NFR5.3 | All page output escaped by the template engine; no unescaped user text | Code review, UI tests |
| NFR5.4 | CSRF token required on every write, including anonymous sign-in; failure answers 403 `csrf_failed` with no session | AC1.2.5 |
| NFR5.5 | Unauthenticated API calls answer 401, wrong role 403, other users' records 404; pages redirect to /login | AC1.3.1–AC1.3.4, AC1.4.13, AC1.5.5 |
| NFR5.6 | Same 401 message for a wrong password and an unknown email | AC1.2.3, AC1.2.4 |
| NFR5.7 | Secrets only from environment variables; `.env.example` committed with no real values; `.env` never committed; `DJANGO_DEBUG` false by default | AC1.1.8, release check |
| NFR6.1 | Logs hold no passwords, tokens, emails or names; audit details hold field changes only | AC1.2.7 |
| NFR14.1 | Length limits: title 1–150, department and location 1–100, description 1–10,000, counted in characters so Bangla text is kept | AC1.4.5, AC1.4.6, AC1.4.9–AC1.4.12 |

**Not in U1:** private CV storage outside the web root (NFR5) is built in u3-apply and the CV download in u4-pipeline-screen; per-object authorisation for interviewers' own records arrives in u5-interviews. U1 supplies the role checks and the 404-for-out-of-scope rule they reuse.

**Threats considered:** credential guessing (uniform 401; Django defaults only, no extra rate limit as in the SRS), CSRF on anonymous writes, privilege escalation between roles, information leaks through errors or logs, SQL injection, stored XSS through job text.
