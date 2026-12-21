# Tech Stack Decisions: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: U1 to U3 `tech-stack-decisions.md`, `prd.md` section 7.1, `team.md`.

## Decisions for U4

U4 adds no technology. It uses the approved stack: Django and DRF for the API, Django templates with Alpine.js (CSP) for the screen, PostgreSQL 17 for the read, pytest and Vitest and Playwright for tests.

| Area | Choice | Why | Alternative rejected |
|---|---|---|---|
| Dhaka day filter | UTC range computed from the Dhaka date, applied in the query | Loads only the page; keeps the U1 time core as the single rule | Loading all rows then filtering in Python |
| Version | Python 3.14, Django 5.2.20 | Unchanged | None |

## Out of scope for U4

- New dependencies: none planned. Hosted deployment and CI: not allowed (C2).
