# Logical Components — u1-foundation

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

| Component | Role | Failure domain | NFR patterns applied |
|---|---|---|---|
| `db` (PostgreSQL 17) | All data, sessions and row locks | If it is down, health answers 503 and every request fails cleanly with the error body | Row lock, lock timeout, checks, `btree_gist` |
| `app` (Django + Gunicorn) | API, pages and seed | Stateless; restarting it loses nothing | Error handler, CSRF, auth classes, request id, paginator |
| `core` | Time, errors, paging, seed command, health | Shared by every area; tested first | One clock, one error mapping |
| `accounts` | Users, sign-in, permissions | — | Hashing, SessionAuth, role checks |
| `audit` | Append-only entries | Written in the caller's transaction | No personal data |
| `jobs` | Job lifecycle | Job row lock serialises edits per job | Lock order, openings floor |

The blast radius is a single request: every write is one transaction, so a failure rolls back that request alone.
