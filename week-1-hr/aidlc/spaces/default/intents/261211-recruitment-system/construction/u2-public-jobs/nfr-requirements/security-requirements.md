# Security Requirements — u2-public-jobs

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U2's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (error body, auth, time helpers, locking, logging); only what U2 adds or checks again is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR1.4 | Every public search field is validated on the server; failures answer 422 naming the field (`q`, `employment_type`, salary fields, `ordering`, `page`, `page_size`) | AC2.1.3, AC2.1.4, AC2.2.7–AC2.2.9 |
| NFR1.5 | Close and reopen answer 404 for an unknown job, 409 for a disallowed state, 422 naming `deadline` or `openings`, in the order of BR5.5 | AC2.5.2, AC2.5.3 (U6) |
| NFR5.9 | The keyword is always a bound parameter, never query syntax; an injection string is treated as text | AC2.2.6 |
| NFR5.10 | Job text on public pages is escaped; no script in a job description runs | AC2.3.7 |
| NFR5.11 | Drafts are never public: 404 on the job page, absent from list and search | AC1.4.7, AC2.3.8 |
| NFR5.12 | Only recruiters close and reopen: 401 not signed in, 403 interviewer, 403 `csrf_failed` without a token | AC2.5.5 |
| NFR6.3 | Close and reopen write audit entries holding actor, time and job fields only (reopen: previous and new status, deadline, and openings when changed, as `{field: {from, to}}`); no personal data; public reads log no search text | AC2.5.6 test asserts the exact details |
| NFR14.2 | Search keyword up to 100 characters, counted in Unicode characters | AC2.2.9 |

**Threats considered:** SQL injection through the keyword, stored XSS through job text shown to the public, draft leakage through the public API or search, privilege escalation on close or reopen, CSRF on staff writes.
