# Security Design: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `security-requirements.md` (S1.1 to S1.9), `logical-components.md`, `functional-spec.md` (sections 3 to 6).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| S1.1 | Accounts: AppUser password handling | The framework's salted password hasher stores and checks the password; no custom hashing |
| S1.2 | Accounts: login view | One failure message for a wrong password and for an unknown email |
| S1.3 | Accounts: permission layer (`require_role` and `require_owner`, contract C6) | Every protected route calls the same two checks in one fixed order: sign-in (401), then role (403), then ownership (404) |
| S1.4 | Settings: session cookie flags | HTTP-only and same-site cookies; the secure flag is read from an environment setting, on outside local runs |
| S1.5 | Framework CSRF protection | Form pages use Django's CSRF middleware. API views use DRF session authentication, which checks CSRF only for a signed-in request, so a signed-out request gets 401 before any CSRF check. Design default (Django); not stated in the SRS |
| S1.6 | Logging filter (observability-design) | Removes password, token and cookie values before a log line is written |
| S1.7 | Repository hygiene and `.env.example` | Excludes `.env`; the Makefile copies `.env.example`; all values there are fake |
| S1.8 | One API error handler | Converts every exception into the ErrorBody shape; an unexpected exception returns a generic 500 and logs the detail without personal data |
| S1.9 | Request serializers (validation layer) | Every input is validated on the server; a bad field gives 422 with `error.fields`; nothing is saved on a failed validation |

## Order of checks (BR1.4)

1. Sign-in: no session returns 401.
2. Role: wrong role returns 403.
3. Ownership: another user's record returns 404.

The order is set once in the permission layer so no route can change it. CSRF is checked only after sign-in succeeds (see S1.5), so a signed-out logout POST returns 401, not 403.

## Not designed in U1

- Login rate limiting and account lock-out (not in the SRS; see security-requirements.md).
