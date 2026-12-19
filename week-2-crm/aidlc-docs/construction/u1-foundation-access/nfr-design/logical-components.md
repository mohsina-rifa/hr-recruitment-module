# Logical Components: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `functional-spec.md`, `rules.md`, `components.md` (Accounts, domain_shared), `contract-summary.md` (C6, C9), the NFR requirement files.

## Components

| Component | What it holds | Depends on |
|---|---|---|
| Accounts | AppUser model; login and logout views; permission classes (`require_role`, `require_owner`) | Framework auth and session |
| domain_shared | Dhaka time core (`dhaka_now`), minute normalization (`normalize_minute`), lock helper signatures (`lock_lead`, `lock_planned`, no body yet) | Nothing in the application |
| API error handler | Converts every error to the ErrorBody shape; generic 500 | Nothing |
| Request log middleware and log filter | Request log without body or cookies; removes secret values | Framework logging |
| Settings | Reads environment values; secure cookie flag; database and log settings | Environment (`.env`) |
| Seed command | Creates the seed users if none exist | Accounts |
| Base layout and login page | Plain HTML, keyboard order, 375 px layout | Accounts (login view) |
| Build tooling | Root Makefile (`install`, `test`, `lint`, `audit`), Dockerfile, `.dockerignore`, Compose file, `.env.example` | Settings |

## Stack

The components use the stack chosen in `tech-stack-decisions.md`: the framework's sessions, password hasher and migrations; DRF serializers for validation; Compose for the three services.

## Boundaries

- Accounts is the only component that checks sign-in and roles; later units call its permission classes (contract C6).
- domain_shared has no entity and no rule of its own; its lock helper is used by U2 and U3.
- The error handler and the log filter apply to every unit, so they are built once here.

## Approved NFR coverage (sub-IDs from requirements.md)

| Sub-ID | Approved NFR | Covered by in U1 |
|---|---|---|
| NFR1.1 | NFR1 concurrency | Not in U1 (U2 and U3) |
| NFR2.1 | NFR2 access control | security-design.md |
| NFR3.1 | NFR3 input and errors | security-design.md |
| NFR4.1 | NFR4 time storage | Not in U1 (U3 and U4; Dhaka core in U1) |
| NFR5.1 | NFR5 local run | reliability-design.md |
| NFR6.1 | NFR6 coverage | observability-design.md |
| NFR7.1 | NFR7 lists | Not in U1 (U2 and U4) |
| NFR8.1 | NFR8 names and text | Not in U1 for search (U2 and U4); display in U1 |
| NFR9.1 | NFR9 screen | performance-design.md |
| NFR10.1 | NFR10 logs | observability-design.md |
| NFR11.1 | NFR11 secrets | security-design.md |

