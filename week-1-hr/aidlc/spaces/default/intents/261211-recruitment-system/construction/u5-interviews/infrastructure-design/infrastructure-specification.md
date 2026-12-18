BMAD agent: Architect (Winston)

Infrastructure for U5, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only. U5 reuses the U1–U4 infrastructure: the same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

## Changes from U4

| Item | Change |
|---|---|
| Containers | None. `db` and `app` as in U1. |
| Database | One Interviews migration, `0001_initial`. It depends on `("core", "0001_btree_gist")`, `("applications", "0003_pipeline_event_append_only_trigger")` and `migrations.swappable_dependency(settings.AUTH_USER_MODEL)`. It creates `Interview` (including the `applicant_key` text column copied from the application's `email_key`) with `on_delete=PROTECT` to Application and User, the check `ends_after_starts`, and the two GiST exclusion constraints `no_interviewer_clash` and `no_applicant_clash` over `TSTZRANGE(starts_at, ends_at, '[)')` for Scheduled and Completed rows (performance-design NFR9.7, reliability-design NFR12.16). It also adds an index on `(status, starts_at)`, which backs the ordered lists of performance-design NFR9.6. |
| Area | `app/interviews/` is already in `INSTALLED_APPS` and in the import-cycle `AREAS`, from U4. `selectors.py` and `services.py` already exist with temporary bodies. U5 replaces `has_completed_interview` and `cancel_scheduled` with real ones (contract C7) and adds the other functions beside them. New files: `models.py`, `rules.py`, `serializers.py`, `api.py`, `views.py`, `seed.py` and `migrations/`. |
| Settings | None new. The 5 s `lock_timeout` comes from U1's `locked()`. |
| URLs | These seven API addresses are new in `config/urls.py`, under `/api/v1/`: `interviews`, `interviews/{id}`, `interviews/{id}/cancel`, `my/interviews`, `my/interviews/{id}`, `my/interviews/{id}/complete` and `users`. The page `/recruiter/interviews` is new. The page `/my/interviews` already exists from U1 (`accounts.views.my_interviews_page`, with a placeholder template). Its route now points to the new `interviews.views.my_interviews_page`, and the U1 placeholder view is removed. |
| Templates and static files | New: `templates/recruiter/interviews.html`, `static/js/interviews-panel.js` and `static/js/my-interviews.js`. Changed: `templates/interviewer/my_interviews.html`, from the U1 placeholder to the real list. It keeps extending the root `base.html` and shows its own page heading and a sign-out link, so the root layout is unchanged. `applicants-panel.js` gains the Schedule dialog, and `templates/recruiter/base.html` gains an Interviews link in its header. Static files are served by WhiteNoise. |
| Dependencies | None added. `requirements.txt` and the npm lock files are unchanged. |
| Seed | `interviews.seed.seed_interviews(recruiter, now)` is imported inside `handle()` and called inside the same `transaction.atomic()` block, after `seed_pipeline`. It uses the two interviewer users that U1's `seed_users` already creates, and returns how many interviews it added. The final message becomes "Seed done: … pipeline moves and N interviews added." It adds nothing when an `Interview` already exists (reliability-design NFR12.17). |
| OpenAPI | `openapi.yaml` is regenerated with `make openapi` for the seven endpoints, and U1's test checks that it matches. |
| `.dockerignore` | Unchanged. |
