# Tech Stack Decisions: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: U1 to U4 `tech-stack-decisions.md`, `prd.md` section 7.1, `team.md`, `functional-spec.md` (U5).

## Decisions for U5

U5 adds no technology. It uses the approved stack: Django and DRF, Django templates with Alpine.js (CSP), PostgreSQL 17 triggers for the append-only history and the two corrections, pytest, Vitest and Playwright.

| Area | Choice | Why | Alternative rejected |
|---|---|---|---|
| Append-only history | PostgreSQL row trigger refusing UPDATE and DELETE, and a statement trigger refusing TRUNCATE | The database refuses direct changes (AC5.4.3, AC5.4.4) | Application check only, which a direct database change bypasses |
| Counts | Computed on read with the Dhaka window | No stored counter to go stale (BR5.6) | A stored counter, which needs updates on every action |

## Out of scope for U5

- New dependencies: none planned. Hosted deployment and CI: not allowed (C2).
