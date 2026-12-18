# Infrastructure Specification — u6-offers

BMAD agent: Architect (Winston)

Infrastructure for U6, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only. U6 reuses the U1–U5 infrastructure: the same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

## Changes from U5

| Item | Change |
|---|---|
| Containers | None. |
| Database | One Offers migration, `0001_initial`. It depends on `("applications", "0003_pipeline_event_append_only_trigger")` and `migrations.swappable_dependency(settings.AUTH_USER_MODEL)`, and creates:<br>• `Clause`;<br>• `Offer`, with the check `offer_salary_not_negative` (`salary >= 0`, added to `core.errors.CHECK_FIELDS` as `salary`), the partial unique constraint `one_open_offer` on `application` where status is draft, sent or accepted (scalability-design NFR7.18), and PROTECT foreign keys to Application and User (`created_by`);<br>• `OfferClause`, with CASCADE to Offer and PROTECT to Clause.<br>No other index is added (performance-design NFR9.9). |
| Area | `app/offers/` is already in `INSTALLED_APPS` and the import-cycle `AREAS`. `selectors.py` and `services.py` already exist with the U1 stubs. U6 replaces `reserved_count`, `has_accepted_offer` and `withdraw_open_offer` (contracts C5 and C8, reliability-design NFR12.22) and adds new files: `models.py`, `rules.py`, `serializers.py`, `api.py`, `views.py`, `seed.py` and `migrations/`. |
| Settings | None new. The 5 s `lock_timeout` comes from U1's `locked()`. |
| URLs | New under `/api/v1/`: `applications/{id}/offers`, `offers`, `offers/{id}`, `offers/{id}/send`, `offers/{id}/response`, `offers/{id}/withdraw` and `clauses`. New pages: `/recruiter/offers` (the Offers page, with the job in the query string) and `/offers/{id}/letter`. |
| Templates and static files | New: `templates/recruiter/offers.html`, `templates/offers/letter.html` (it extends the root `base.html` and adds a print stylesheet block that hides the header and navigation), `static/js/offers-panel.js` and `static/js/offers-page.js`. Changed: `applicants-panel.js` and `recruiter/applicants_table.html` gain the Offers button for rows at Offer, and `recruiter/base.html` gains an Offers link. `app.css` gains `@media print` rules that hide the root layout's header, navigation and footer and every element marked `.no-print`, so only the letter prints. Static files are served by WhiteNoise. |
| Dependencies | None added. `requirements.txt` and the npm lock files are unchanged. |
| Seed | `offers.seed.seed_offers(recruiter, now)` is imported inside `handle()` and called in the same `transaction.atomic()` block, after `seed_interviews`. It adds the clause catalogue when it is empty: common, permanent and contract clauses, some in Bangla. When no `Offer` exists, it moves the seed applicant whom `seed_interviews` left at Interview with a Completed interview to Offer through `PipelineService.move`. It then creates and sends one offer through `OfferService`, with an expiry 14 days ahead. A second run finds an offer and adds nothing (reliability-design NFR12.21). The final message becomes "Seed done: … N interviews and N offers added." |
| OpenAPI | `openapi.yaml` is regenerated with `make openapi` for the new endpoints. U1's test checks that it matches. |
| `.dockerignore` | Unchanged. |
