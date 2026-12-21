# Build and Test Summary

## Overall status
- Build: success (`docker compose up --build` on the isolated fresh-clone copy; `make lint`, `make audit`, OpenAPI validation and `make test` all exit 0).
- Test types generated: build instructions, integration test instructions (Standard strategy), results, cross-unit traceability.
- Coverage: API 95.47% (floor 80%); web 91.61% (floor 65%). Per unit: unit and API tests cover U1 to U5 (see the per-unit `code-generation/unit-test-instructions.md`).
- Readiness: build-ready YES; test-ready PARTIAL (see the matrix); deployment-ready N/A (local execution only, per team rule).

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| T01 | NFR1 Concurrency | Two simultaneous requests for one owner, date and minute: one 201, one 409; two clashing reassignments: one succeeds | Met in API tests | test-results.md check 1 (API, 383 passed): test_two_concurrent_plans_for_one_slot_give_one_201_and_one_409; test_two_concurrent_clashing_reassignments_give_one_200_and_one_409 | build-and-test | Met |
| T02 | NFR2 Access control | 401, 403, 404 by rule; ownership checked on the server | Met | check 1: test_no_session_is_refused_with_401; test_wrong_role_is_refused_with_403; test_another_salesperson_record_returns_404; test_check_order_is_401_then_403_then_404 | build-and-test | Met |
| T03 | NFR3 Input and errors | 422 naming fields; 409 on conflict; no stack trace | Met | check 1: test_missing_or_invalid_field_returns_422_naming_each_field; test_conflicting_request_returns_409_with_message; test_unexpected_error_returns_no_stack_trace | build-and-test | Met |
| T04 | NFR4 Time storage | UTC storage; Dhaka display | Met | check 1: test_seventeen_thirty_utc_on_18_december_is_18_december_in_dhaka; test_stored_times_are_utc | build-and-test | Met |
| T05 | NFR5 Local run (AC1.1.1, AC1.1.2) | `docker compose up` starts every service on a fresh clone; `make install` and `make test` work on a fresh clone | Compose part Met (services healthy, login 200, seed loaded). Host `make install` and `make test` on a fresh clone not run | check 6 (isolated copy, Compose only) | build-and-test (user runs `make install` and `make test` on a fresh clone, or approves a host install) | Unverified |
| T06 | NFR6 Coverage | API at least 80%, web at least 65%, reported per part | Met | check 1: API 95.47%; web 91.61% | build-and-test | Met |
| T07 | NFR7 Lists | 50 per page; 120 items give 50 and 20; stable order | Met | check 1: test_page_one_of_120_items_shows_50; test_page_three_of_120_items_shows_20; test_same_list_opened_twice_has_the_same_order | build-and-test | Met |
| T08 | NFR8 Names and text | Bangla and English accepted, stored, listed unchanged, and found by a search on those letters | Met: lead search by name and follow-up note, case-insensitive, Bangla and English as written, role-scoped and paged (option A, message efd9ca7a) | check 1: test_nfr8_a_bangla_lead_name_is_found_by_search; test_ac1_5_5_a_bangla_note_is_found_by_search_and_its_lead_is_listed; test_a_salesperson_search_never_returns_another_salespersons_lead. Browser: check 15 (e2e/search.spec.mjs, Chromium) | build-and-test | Met |
| T09 | NFR9 Screen | Keyboard-only main flows; 375 px readable | Met in a real browser engine (Chromium via Playwright) | check 1: Playwright 11 passed (chromium-375 project) | build-and-test | Met |
| T10 | NFR10 Logs | No password, token or personal data in logs | Met | check 1: test_logs_hold_no_password_or_token; test_logs_hold_no_personal_data; test_logs_hold_no_lead_name; test_worklist_request_log_holds_no_note_or_lead_name; test_the_follow_up_note_is_not_written_to_the_logs | build-and-test | Met |
| T11 | NFR11 Secrets (AC1.6.4) | No `.env` and no secret committed; `.env.example` with fake values | `.env.example` fake values Met (test_env_example_has_fake_values; .dockerignore test). The repository tracked-file scan is not run (needs `git ls-files`, a Git operation not run in this pass) | check 1 (test_project_files) | build-and-test (user runs the tracked-file check) | Unverified |
| T12 | AC1.1.1 Compose builds and starts all services | Pass | Met | check 6 | build-and-test | Met |
| T13 | AC1.1.5 Local only, no hosted deployment or CI | No hosted-deployment or CI pipeline required; application port local only | Met: no CI workflow or hosted-deployment config in the tree (`.github` holds only AI-tool runtime files). Application port bound to `127.0.0.1` (compose.yaml line 29; `docker compose config` shows `host_ip: 127.0.0.1`) | Tree inspection; compose config check (test-results.md check 10) | build-and-test | Met |
| T14 | OpenAPI export valid (team rule) | `--validate --fail-on-warn` exit 0 and export matches file | Met | check 5 | build-and-test | Met |
| T15 | CI obligation (testing contract) | CI runs the tests before merge | N/A: the plan runs no CI Pipeline (`ci-pipeline` is SKIP in aidlc-state.md) | aidlc-state.md | ci-pipeline (not in plan) | N/A |

## Remaining QA findings
1. **T05 fresh-clone host run (Unverified).** `make install` and `make test` on a fresh clone were not run. Requested from the user: in a new folder, `git clone <repo> crm-fresh && cd crm-fresh && make install && make test`, and report the exit codes. This installs host dependencies.
2. **T11 secret scan (Unverified).** The tracked-file check needs `git ls-files`, a Git operation this pass did not run. Requested from the user: `git ls-files | grep -E '(^|/)\.env$'` in the repository. Expected output: nothing.
3. **Scratch file outside the project.** A stray empty file `/tmp_lint_null` was created at the filesystem root by a shell redirect during this pass. It could not be removed (the safety check blocked the removal). The user should delete it.
4. **AI-tool folder.** `.github/modernize/` holds AI-tool runtime files. It is now excluded in .gitignore (project block); review that change before committing.
5. **Excel copies.** Regenerated from the Markdown, so the workbook text may differ in layout from the earlier flat copies.

## Known limitations and outstanding items
- The development stack's application container may still be running; stop it with `docker compose stop application` when no longer needed.
