# NFR Design Questions — u5-interviews

BMAD agent: Architect (Winston)

There are no open questions. U5 reuses the patterns U1–U4 already set:
- the `core.locking.locked()` transaction with its 5 s lock timeout;
- `core.errors.to_problem`, which already maps `no_interviewer_clash` and `no_applicant_clash` to 409;
- `core.auth` roles and CSRF;
- `core.pagination.paginate_or_first`;
- `core.time.touches_weekend`;
- `audit.services.record`;
- the U2 and U4 page pattern.

The only new pattern is the pair of PostgreSQL exclusion constraints. The approved SRS and contract C9 already decided them.
