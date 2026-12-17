# Security Design — u2-public-jobs

BMAD agent: Architect (Winston)

Designs for the U2 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U2's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U2 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the paginator and the JSON logger) and adds only what is listed here.

| Requirement | Design |
|---|---|
| NFR1.4 | A `PublicJobFilter` (django-filter) plus a query serializer validate `q` (≤ 100 chars), `employment_type`, salary ends (whole numbers ≥ 0, min ≤ max when both), `ordering` (only `-published_at`), `page` ≥ 1 and `page_size` 1–100; failures raise `Invalid(field)` → 422 through U1's handler. The page view uses the same filter and shows messages beside the fields |
| NFR1.5 | `close_job` and `reopen_job` services: the view checks auth, role and CSRF; the service fetches the job (404), takes the lock, then raises `Conflict` (409) or `Invalid` (422) in the order of BR5.5 |
| NFR5.9 | The keyword is NFC-normalised and passed as a bound parameter to Django's case-insensitive contains lookup on title and description. That lookup already escapes `%`, `_` and `\` on PostgreSQL, so no manual escaping is added (doing both would double-escape and break a search for `50%`). A test searches for `%`, `_` and `\` and expects only the jobs containing them literally. Stored job text is NFC-normalised on save by the Jobs serializer, so both sides compare in the same form. No query text is built from input |
| NFR5.10 | Public templates rely on Django auto-escaping; no `|safe` on job fields; `linebreaksbr` only after escaping |
| NFR5.11 | Every public query starts from `public_jobs(now)`, which excludes drafts; the job page uses `get_public_job(id)` that answers 404 for draft or missing |
| NFR5.12 | Close and reopen API views use `SessionAuth` + `IsRecruiter`; CSRF enforced as in U1 (403 `csrf_failed`) |
| NFR6.3 | `audit.record(actor, "job.closed" \| "job.reopened", job, details)` inside the same transaction; details hold only job fields: for `job.reopened`, `{status: {from, to}, deadline: {from, to}}` plus `openings: {from, to}` only when openings changed, with the previous values read under the lock before the update |
| NFR14.2 | Serializer `max_length=100` on `q`, counted in characters |
