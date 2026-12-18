# Tech Stack Decisions — u2-public-jobs

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U2's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (error body, auth, time helpers, locking, logging); only what U2 adds or checks again is listed.

| ID | Area | Choice | Why |
|---|---|---|---|
| NFR4.2 | Bangla search | NFC-normalise the keyword and compare case-insensitively against NFC text in title and description (`ILIKE` with a bound parameter, as in the SRS) | AC2.2.4, AC2.2.5 |
| NFR11.3 | Public pages | Server-rendered Django templates with a plain GET search form; no JavaScript needed; readable at 360 px; keyboard usable; notices in words | AC2.1.6–AC2.1.8, AC2.3.6 |
| NFR10.2 | API contract | `/public/jobs`, `/public/jobs/{id}`, `/jobs/{id}/close` and `/jobs/{id}/reopen` added to the committed `openapi.yaml`, checked by the U1 test | AC1.1.5 |
| NFR12.7 | Filtering | django-filter (as listed in the SRS Tech Stack) for keyword, department, location, type and salary | SRS Tech Stack |
| NFR13.3 | Quality | Same tools and limits as U1 (Ruff, djLint, ESLint, jscpd, pip-audit, npm audit) | NFR13 |
