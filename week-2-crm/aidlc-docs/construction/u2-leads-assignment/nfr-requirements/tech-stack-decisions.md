# Tech Stack Decisions: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: U1 `tech-stack-decisions.md` (approved stack and the Python 3.14 version change), `prd.md` section 7.1, `contract-summary.md` (C8, C9, C10), `team.md` (Testing Posture, Code Style).

## Decisions for U2

U2 adds no technology. It uses the approved stack that U1 built. The choices below are how U2 uses it.

| Area | Choice | Why | Alternative rejected |
|---|---|---|---|
| Lead locking | PostgreSQL row lock on the lead (`select_for_update` through the shared helper `lock_lead` in `domain_shared`) inside one transaction | NFR1.1 and contract C9: the second reassignment must see the new owner | Application-level lock: does not hold across processes |
| Lead event detail | A JSON field on `lead_event` (PostgreSQL) | Holds from and to of a REASSIGNED event without a column per event kind | One column per kind: grows with U3 events |
| API | Django REST framework views and serializers, documented by drf-spectacular into `docs/api/openapi.yaml` | Same as U1; the schema file is updated when U2's routes exist | Hand-written schema: would drift |
| Screens | Django templates with Alpine.js (CSP build), vendored | Same as U1; no new runtime | A single-page app: not in the approved stack |
| Tests | pytest and pytest-django for unit and API tests; Vitest for the screen; Playwright in `e2e/` for the main flow | Same as U1; floors API 80%, web 65% kept | None added |
| Version | Python 3.14 and Django 5.2.20 (version change approved earlier, message 5ba18b4f) | Unchanged | None |

## Out of scope for U2

- Hosted deployment and CI: not allowed (C2, team.md Deployment).
- Any new dependency: none is planned. One that the build later needs goes into the plan first.
