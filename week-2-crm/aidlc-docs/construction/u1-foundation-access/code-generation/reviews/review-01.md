## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-19
**Iteration:** 1
**Verdict Dictated:** no

Verdict: READY

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | crm/settings.py:93-100 and accounts/authentication.py:16-19 | CSRF is enforced only for a signed-in request, so the login POST of a signed-out visitor carries no CSRF check. The login form still renders a CSRF token, which suggests the check is expected. Login CSRF is low risk here (no state worth planting) and the behaviour is documented in the module docstring. | Record in code-summary.md that login is deliberately CSRF-exempt for signed-out requests, or enforce CSRF on the login view. | New |
| R-02 | Minor | accounts/views.py:40-45 | `password = password if isinstance(password, str) else password` is a no-op line. | Remove the line. | New |
| R-03 | Minor | accounts/views.py:50-67 | A password longer than 1024 characters is checked after the blank-credentials 401 but before the hash check, so it returns 422 and is not hashed. That is sound. The 422 for a malformed email precedes the user lookup, so it reveals nothing about which accounts exist. | None. Recorded as a check that passed. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| make test | 57 passed, API coverage 90.99% (floor 80%); 12 screen tests passed; 2 e2e tests passed | Meets the team floors (API 80%, web 65%). |
| make lint | Passes (djlint 0 files to update; eslint ran without error) | Clean. |
| make audit | Not re-run; coordinator reports it passes | Taken from the coordinator. |

### Judgement on the recorded deviations

1. 401 for missing or blank credentials, 422 naming the field for malformed email or non-text: consistent and implemented in login_view; the same message is used for an unknown email and a wrong password. Acceptable.
2. Plain AppUser model with PBKDF2 hashing through the framework hasher, a random salt, and only the user id kept in the session. Acceptable. The session key is cycled on login (fixation guard).
3. Database port published on 127.0.0.1 only (compose.yaml). Acceptable and commented.
4. Test-only probe routes for permission and 409 tests live under tests/api/urls.py and are not in the production URL conf. Acceptable.
5. Generic 500 with code `server_error`, which logs only the exception class and the path. This matches the no-stack-trace and no-personal-data rule.
6. Bangla display tests are rendered server-side in the API layer. Acceptable for U1.
7. lock_lead and lock_planned raise NotImplementedError until U2 and U3, so they cannot be mistaken for working locks. Acceptable if the code summary says so, which the brief states it does.

Round fixes: the login form uses POST with an explicit action, which removes the credentials-in-URL leak. The e2e run shows the Alpine order works and collectstatic runs. The vitest bump and the ESLint scope change are unrelated to the unit's behaviour, and both are recorded.

Secrets: .env.example holds only fake values; settings read everything from the environment; the log filter redacts secrets; the log lines seen in the e2e output carry only user_id and path.

### Suggestions

- Set the session cookie Secure flag by default for any non-local profile, and note it in the run instructions.
- Add a login rate limit or lockout note to the backlog for a later unit.

### Summary

U1 is sound and secure for its scope, the tests and lint pass, and the record is honest about its deviations. Only minor cleanups remain.
