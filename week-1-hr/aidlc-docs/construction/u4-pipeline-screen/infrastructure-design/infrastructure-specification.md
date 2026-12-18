# Infrastructure Specification — u4-pipeline-screen

BMAD agent: Architect (Winston)

Infrastructure for U4, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only. U4 reuses the U1–U3 infrastructure: the same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

## Changes from U3

| Item | Change |
|---|---|
| Containers | None. `db` and `app` as in U1. |
| Database | Two Applications migrations. `0002` creates `PipelineEvent` with `on_delete=PROTECT` to Application and User, and adds the indexes on `(application, created_at, id)` and on Application `(step, created_at)` (performance-design NFR9.5, reliability-design NFR12.12). `0003` adds the append-only trigger on `applications_pipelineevent`; its reverse drops it. |
| New area | `app/interviews/` (`apps.py`, `selectors.py`, `services.py`; no models, so no migration) is added to `INSTALLED_APPS` in `config/settings.py`, and `interviews` is added to `AREAS` in `core/tests/test_import_cycles.py`, for the temporary checks (reliability-design BR5.1). U5 adds its models and first migration. |
| Offers area | `app/offers/services.py` is added beside the existing `selectors.py`, holding the temporary `withdraw_open_offer`. |
| CV storage | Unchanged. U4 only reads from U3's `PRIVATE_MEDIA_ROOT/cvs` through the recruiter download view (security-design NFR5.22). |
| Settings | None new. The 5 s `lock_timeout` comes from U1's `locked()`. |
| URLs | Five API addresses under `/api/v1/applications…` and the page `/recruiter/applicants`, added to `config/urls.py`. |
| Static files | `static/js/applicants-panel.js`, served by WhiteNoise from the existing static folder. |
| Dependencies | None added. `requirements.txt` and the npm lock files are unchanged. |
| Seed | `seed_pipeline` is called from `accounts/management/commands/seed.py` after `seed_applications`; it runs when `SEED_ON_START=true` and no `PipelineEvent` exists (reliability-design NFR12.13). |
| OpenAPI | `openapi.yaml` regenerated with `make openapi` for the five endpoints; U1's test checks that it matches. |
| Shared helper | `core/pagination.py` gains `paginate_or_first` (scalability-design NFR8.5). |
| `.dockerignore` | Unchanged. |
