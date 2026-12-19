# Security Requirements: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR2.1, NFR3.1, NFR10.1, NFR11.1, A1), `functional-spec.md` (sections 3 to 6), `rules.md` (BR1.1 to BR1.8, BR1.11).

## Requirements for U1

| ID | Requirement | Source | Test (named after its criterion) |
|---|---|---|---|
| S1.1 | Passwords are stored as salted one-way hashes; the framework's password hasher is used, not a custom one. | NFR2.1; BR1.2; AC1.2.4 | Database row check: no plain password |
| S1.2 | Login returns the same 401 message for a wrong password and for an unknown email, so the response does not reveal which account exists. | NFR2.1; BR1.1; AC1.2.2 | API test with wrong password and unknown email |
| S1.3 | Every protected route checks sign-in, role and ownership on the server, in the order 401, 403, 404. | NFR2.1; BR1.3 to BR1.5; AC1.3.1 to AC1.3.5 | API tests per route |
| S1.4 | Session cookies are HTTP-only and same-site; the secure flag is set outside local runs. | Design default (Django); not stated in the SRS | Settings test with the production flag |
| S1.5 | Every form and state-changing request carries CSRF protection. | Design default (Django); not stated in the SRS | API test: a POST without token is refused |
| S1.6 | Logs never hold a password, a token or personal data. | NFR10.1; BR1.8; AC1.2.5, AC1.6.5 | Log scan after the test run |
| S1.7 | No secret is committed; `.env.example` holds fake values for every setting. | NFR11.1; BR1.11; AC1.6.4 | Repository scan |
| S1.9 | Every input is checked on the server; a bad field returns 422 naming each bad field, and a request with a bad field saves nothing. | NFR3.1; BR1.6; AC1.4.1, AC1.4.3, AC1.4.5 | API tests: one good and one bad input per endpoint |
| S1.8 | The server never shows a stack trace or internal error text; an unexpected failure returns a generic 500. | NFR3.1; BR1.7; AC1.4.4 | Forced-error API test |

## Not required by the SRS

- Login rate limiting and account lock-out are not in the SRS and are not added. They can be raised as a change request.

## Out of scope for U1

- Authorization on leads, follow-ups and history: U2 to U5.
