# Logical Components — u4-pipeline-screen

BMAD agent: Architect (Winston)

The choices in `tech-stack-decisions.md` (NFR4.4, NFR14.4, NFR11.6, NFR11.7, NFR10.4, NFR13.5) need no new pattern. Reasons are handled by `MoveSerializer`. The screen follows the U2 panel. The five endpoints are added to `openapi.yaml`. No dependency is added.

All components run in the one Django app process started by `docker compose up`, with the one PostgreSQL database and the private media volume (team.md, Deployment).

| Component | Area | Holds | NFRs |
|---|---|---|---|
| `applications.rules.allowed_moves` | Applications | The pure move table (BR1.1) returning `{to_step: Move(kind, reason_required)}` | NFR1.10 |
| `applications.services.PipelineService` | Applications | `move(application_id, actor, now, to_step, reason, version)`: locks, checks, writes and side effects | NFR1.9, NFR7.10–NFR7.12, NFR12.11, NFR6.10 |
| `applications.models.PipelineEvent` | Applications | The append-only history with an append-only queryset, backed by a database trigger that refuses UPDATE and DELETE | NFR12.12 |
| `applications.selectors` | Applications | `applicant_rows`, `step_counts`, `history_for`, `get_for_update`, and the real `hired_count` and `hired_count_subquery` | NFR9.5, NFR8.5, NFR8.6 |
| `applications.api` | Applications | `ApplicationListView`, `ApplicationDetailView`, `ApplicationMoveView`, `ApplicationHistoryView`, `ApplicationCvView` | NFR5.20–NFR5.22, NFR6.7–NFR6.9 |
| `applications.views.recruiter_applicants_page` + `templates/recruiter/applicants.html` + `static/js/applicants-panel.js` | RecruiterScreen | The applicants panel, Move dialog and history panel | NFR5.23, NFR11.6, NFR11.7 |
| `interviews` (new skeleton) | Interviews | Temporary `has_completed_interview` and `cancel_scheduled` | BR5.1 |
| `offers.selectors` / `offers.services` | Offers | Temporary `has_accepted_offer` (selectors) and `withdraw_open_offer` (new services) | BR5.1 |
| `core.locking`, `core.errors`, `core.pagination`, `core.auth`, `audit.services` | Core, Audit | Reused unchanged (`to_problem` already passes `Conflict.extra`), apart from the new shared `paginate_or_first` helper | — |

**Failure domains and blast radius:**
- A move touches one job row lock and one application row lock for at most 5 s. A stuck move blocks only other moves, applies, closes and reopens on the same job, and those answer 409 `try_again`.
- A missing CV file affects only that download (404).
- The screen's API failures stay inside the panel, as error messages; the page itself still renders.
