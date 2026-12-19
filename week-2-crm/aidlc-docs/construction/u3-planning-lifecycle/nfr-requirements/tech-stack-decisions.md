# Tech Stack Decisions: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: U1 and U2 `tech-stack-decisions.md`, `prd.md` section 7.1, `contract-summary.md` (C3, C7, C9, C10), `team.md`.

## Decisions for U3

U3 adds no technology. The choices below are how U3 uses the approved stack.

| Area | Choice | Why | Alternative rejected |
|---|---|---|---|
| Locking | PostgreSQL row locks: `lock_lead` then `lock_planned` (both in domain_shared) inside one transaction, in ascending id order | NFR1.1 and SRS 3.9: the only order that avoids deadlock across planning and reassignment | Application-level lock: does not hold across processes |
| Clash guard | Partial unique index on follow_up (owner_id, Dhaka date, Dhaka minute) WHERE status = PLANNED | Final guard for concurrent requests (BR3.5) | Application check only: races under concurrency |
| Terminal lock | Database trigger refusing changes to locked fields of DONE or CANCELLED rows | AC3.6.4 requires the database to refuse direct changes | Application check only |
| API, screens, tests | Same as U1 and U2: DRF, drf-spectacular, Django templates with Alpine.js (CSP), pytest, Vitest, Playwright | Approved stack; floors kept | None added |
| Version | Python 3.14, Django 5.2.20 | Unchanged (approved earlier) | None |

## Out of scope for U3

- Hosted deployment and CI: not allowed (C2, team.md Deployment).
- New dependencies: none planned.
