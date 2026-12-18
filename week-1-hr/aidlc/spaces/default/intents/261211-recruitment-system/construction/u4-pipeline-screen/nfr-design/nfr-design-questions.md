# NFR Design Questions — u4-pipeline-screen

BMAD agent: Architect (Winston)

No open questions. Every design below reuses a pattern already built and approved in U1–U3:
- recruiter permissions with the role checked before CSRF (`IsRecruiter`, `RoleBeforeCsrf`);
- the one error body (`core/errors.py`);
- the lock helper (`core.locking.locked()`) with `jobs.selectors.lock_job`;
- the append-only model pattern of `audit.AuditEntry`;
- paging (`core/pagination.py`);
- the JSON logger with request ids;
- the U2 recruiter jobs panel, built with Alpine and the shared `api.js`.

U4's NFR requirements fix every target, so nothing is left for the person to choose.
