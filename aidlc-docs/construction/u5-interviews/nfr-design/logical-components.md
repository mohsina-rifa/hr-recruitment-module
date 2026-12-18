# Logical Components — u5-interviews

BMAD agent: Architect (Winston)

Designs the U5 NFR requirements in `../nfr-requirements/` using the functional design (`functional-spec.md` W1–W6), `contract-summary.md` (C1, C7, C9) and the shared U1 parts. Everything runs in the one Django process and the one PostgreSQL database (team.md, Deployment).

The choices in `tech-stack-decisions.md` (NFR4.5, NFR14.5, NFR11.8, NFR11.9, NFR10.5, NFR13.6) add no dependency. Text limits sit in the serializers. The pages follow the U2 and U4 pattern. The endpoints go into `openapi.yaml`.

| Component | Area | Holds | NFRs |
|---|---|---|---|
| `interviews.models.Interview` + migration `0001_initial` | Interviews | The table, the `ends_after_starts` check, the two named exclusion constraints, and PROTECT foreign keys | NFR9.7, NFR12.16 |
| `interviews.rules` | Interviews | `weekend_field(start, end)`, and the list-order key | NFR3.1 |
| `interviews.services.InterviewService` | Interviews | `schedule`, `reschedule`, `cancel`, `complete`; the real `cancel_scheduled` | NFR1.12, NFR7.13, NFR7.14, NFR12.14, NFR12.15, NFR6.11, NFR6.12 |
| `interviews.selectors` | Interviews | `recruiter_list`, `mine`, `interviewers`, and the real `has_completed_interview` | NFR9.6, NFR8.7 |
| `interviews.serializers` / `interviews.api` | Interviews | The request and response shapes, and the seven endpoints | NFR1.11, NFR5.24–NFR5.27, NFR2.5 |
| `interviews.views` + `templates/recruiter/interviews.html` + `templates/interviewer/my_interviews.html` + `static/js/interviews-panel.js` + `static/js/my-interviews.js` | RecruiterScreen, Interviews | The Interviews page and the My interviews page | NFR5.28, NFR11.8, NFR11.9 |
| `applicants-panel.js` (U4) | RecruiterScreen | A "Schedule interview" button and dialog for rows at Interview | NFR11.9 |
| `interviews.seed` | Interviews | Idempotent seed through the service | NFR12.17 |
| `core.locking`, `core.errors`, `core.auth`, `core.pagination`, `core.time`, `audit.services` | Core, Audit | Reused unchanged | — |

**Failure domains and blast radius:**
- An interview write holds one application row lock and one interview row lock, each for at most 5 s. A stuck write blocks only moves and other interview writes for that applicant, and those answer 409 `try_again`.
- A clash affects only the booking being made.
- A failed panel request stays inside the panel as an error message, and the page still renders.
