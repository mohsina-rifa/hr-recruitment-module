# Functional Specification: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `unit-of-work.md` (U1), `stories.md` (US1.1 to US1.6), `components.md` (Accounts, domain_shared), `contract-summary.md` (C1, C6, C9, sections 2 to 6), `requirements.md` (FR5.1, FR5.2, NFR2, NFR3, NFR5 to NFR11).
Source of truth here: the workflows and the session state machine. Entities and rules are in `entities.md` and `rules.md`.

## 1. Scope of U1

- Stories this Unit implements: US1.1, US1.2, US1.3, US1.4, US1.5, US1.6.
- Builds: the Accounts component (login, logout, session, password hashing, role check), `domain_shared` (Dhaka time core, minute normalization, lock helper placeholder used by U2 and U3), the root Makefile (`install`, `test`, `lint`, `audit`), the Dockerfile, `.dockerignore`, the Compose file, `.env.example`, seed users, coverage reports, logging rules, and the base screen (login page and main layout).
- Does not build: leads, follow-ups, history or the worklist. Those belong to U2 to U5.

## 2. Endpoints in U1

| Endpoint | Caller | Result |
|---|---|---|
| `POST /api/auth/login` | Anyone | 200 signed in; 401 wrong or missing credentials; 422 bad input |
| `POST /api/auth/logout` | Signed-in user | 204 signed out; 401 not signed in |

Every other route added later checks sign-in, role and ownership through the Accounts role check (contract C6).

## 3. Workflow: log in (US1.2)

1. The user opens the login page (keyboard reachable, BR1.13).
2. The user enters email and password and submits.
3. The server checks the input. A missing or blank email or password is no credential and returns 401 (BR1.3, US1.2 AC3). A malformed field (for example an email that is not an address) returns 422 with the field named (BR1.6).
4. The server looks up the email and checks the password hash (BR1.1, BR1.2).
5. IF both match THEN the session starts with the user's single role and the main layout is shown.
6. IF either does not match THEN the server returns 401 with the same message for both (no hint which one was wrong) and the user stays signed out.
7. The log line for the attempt holds no password and no token (BR1.8).

## 4. Workflow: access a protected route (US1.3)

1. A request arrives at a protected route.
2. Check sign-in (BR1.3). IF no session THEN 401 and stop.
3. Check the role for the action (BR1.5). IF the role is not allowed THEN 403 and stop.
4. Check ownership of the record (BR1.5). IF the record is another user's and the caller is a Salesperson THEN 404 and stop.
5. Otherwise the request runs on the server; the screen plays no part in the decision.

## 5. Workflow: bad input (US1.4)

1. The server checks each field before any change (BR1.6).
2. IF a field is bad THEN 422 with `error.fields` naming each bad field and no change is saved.
3. IF the request conflicts with current data THEN 409 with a clear message (BR1.7).
4. IF the server fails unexpectedly THEN 500 with a generic message; the detail goes to the server log without personal data, and the client sees no stack trace (BR1.7, BR1.8).

## 6. Workflow: log out

1. The signed-in user chooses sign out.
2. The session ends and the server returns 204.
3. A later protected request returns 401 (BR1.3).

## 7. Session state machine

| From | Event | To | Guard |
|---|---|---|---|
| Signed out | Login succeeds | Signed in | BR1.1 |
| Signed out | Login fails | Signed out | 401 returned |
| Signed in | Logout | Signed out | session ended |

## 8. Seed data and start-up (US1.1)

1. On a fresh clone `docker compose up` builds and starts the application and the database; each waits for the database through a health check.
2. Migrations create or update the schema (BR1.12).
3. IF no users exist THEN the seed loads one manager and several salespeople, so the app can be tried at once. Seed passwords are read from environment settings (never committed); `.env.example` holds only fake values for them, and the Makefile copies it to `.env`.
4. `make install` and `make test` run with no hand-made `.env` (the Makefile copies `.env.example`).

## 9. Base screen (US1.5)

- Login page and main layout, plain labels, no decorative text (BR1.13).
- Keyboard alone reaches the login form, every main link, and every control.
- Content fits 375 px wide with no cut-off.
- Names and text are shown exactly as entered, including Bangla, and a search matches the text as written (BR1.14).
- Times, when shown in this Unit, are labelled Dhaka time (UTC+6), using the Dhaka time core (BR1.9).

## 10. Shared helpers built in U1

- `domain_shared` provides the lock helper with the signatures in contract-summary.md C9 (`lock_lead`, `lock_planned`) so U2 and U3 can use them. U1 gives no rule of its own to the lock order; the order is the SRS 3.9 rule, applied by U2 and U3.
- `normalize_minute` and `dhaka_now` are the Dhaka time core (BR1.9, BR1.10).

## 11. Test and coverage obligations (US1.6)

- The test command writes a line-coverage report for the API and the web screen; the API must reach 80% and the web 65% (BR1.15).
- No secret is committed; `.env.example` lists every setting with fake values (BR1.11).
- Each acceptance criterion and each edge case has a test named after it (team practice, `team.md` Testing Posture).

## 12. Derived views

### Entity relationship (derived from entities.md; the YAML there is the source of truth)

```mermaid
erDiagram
    APP_USER {
        int id PK
        text email UK
        text password_hash
        enum role
        text full_name
    }
```

Text fallback: one table, APP_USER, with the columns above. No relationship in U1.

### Rules summary (derived from rules.md)

| Rule | Summary |
|---|---|
| BR1.1 | Login with email and password gives one role; wrong credentials give 401 |
| BR1.2 | Passwords are stored as hashes only |
| BR1.3 | Protected routes need sign-in (401) |
| BR1.4 | Check order 401, then 403, then 404 |
| BR1.5 | Role and ownership are checked on the server |
| BR1.6 | Every input is checked; bad fields give 422 |
| BR1.7 | One error body shape; no stack trace |
| BR1.8 | Logs hold no password, token or personal data |
| BR1.9 | Dhaka time is UTC+6; the day starts at 00:00 Dhaka |
| BR1.10 | Times compare to the minute |
| BR1.11 | Secrets stay out of Git |
| BR1.12 | Migrations build the schema; seed loads users on first start |
| BR1.13 | Screen: plain labels, keyboard, 375 px |
| BR1.14 | Text stored and shown as entered |
| BR1.15 | Coverage per part; thresholds 80% API, 65% web |
