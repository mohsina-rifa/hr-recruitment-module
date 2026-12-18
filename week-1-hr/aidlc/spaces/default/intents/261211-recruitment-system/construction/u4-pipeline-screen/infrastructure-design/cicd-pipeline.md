# CI/CD Pipeline — u4-pipeline-screen

BMAD agent: Architect (Winston)

Infrastructure for U4, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only.

There is no hosted CI and no deployment pipeline (team.md Deployment). The local gate before every push stays U1's: `make lint`, `make audit` and `make test` (pytest ≥ 80%, Vitest ≥ 65%, Playwright). U4 adds its tests to the same suites:

- **pytest:**
  - AC-named scenario tests for US4.1–US4.9, plus AC2.4.5, AC3.2.2 and AC3.2.3;
  - unit tests for `allowed_moves` and reason handling;
  - append-only tests at the model, queryset and API levels;
  - the barrier concurrency test and the real 5 s lock-wait test (scalability-design NFR7.10, NFR7.12);
  - the side-effect rollback test (reliability-design NFR12.11);
  - the query-count test (performance-design NFR9.5);
  - log tests and the seed test;
  - the `hired_count` integration test (sets Hired directly and checks the count and the is-open rule).
- **Named pytest groups:** traceability points at these groups.
  - Validation and refusal: unknown `to_step`, version, reason length, and Bangla reason kept unchanged (NFR1.9, NFR4.4, NFR14.4). Also the 409 body with `current_step` and `allowed_moves` (NFR1.10) and the stale version (NFR7.11).
  - Access: 401, 403 and 404 on every endpoint and the page (NFR5.20); CSRF on moves (NFR5.21).
  - CV download: attachment headers, nosniff, no-store, a Bangla original name, and a missing file → 404 (NFR5.22).
  - Escaping: a name and a reason containing markup are shown as text (NFR5.23).
  - Paging: `page_size` 101 → 422 on the list and on history; a page past the end → page 1 (NFR8.5, NFR8.6). Unit tests for `paginate_or_first`, and the existing U2 jobs-panel paging tests kept green as the regression check.
  - Time: stored in UTC, shown in Dhaka time (NFR2.4).
- **Import-cycle test:** `interviews` is added to `AREAS` in the ADR-002 import-cycle test.
- **Vitest:** the applicants panel script (filters in the link, loading, empty and error states, the dialog's sending state, 409 and 422 messages, the history panel).
- **Playwright:** a recruiter moves an applicant forward, back with a reason, rejects and undoes, and records a withdrawal; a refused move keeps the dialog open; the history panel; the CV download; the keyboard-only dialog; phone width. Each runs on desktop and phone.
- **Migrations:** the existing pytest `makemigrations --check` test catches a missing `PipelineEvent` migration.
- `make audit` runs unchanged, since no dependency is added.
