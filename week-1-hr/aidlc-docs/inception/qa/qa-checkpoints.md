# Acme Digital Recruitment System — QA Checkpoints

BMAD agent: QA (Quinn)

Project: project-2, Recruitment. Test design for all 39 approved user stories (`user-stories.md`), covering every one of the 289 acceptance criteria. Built with the BMAD test-design method and prioritised by the risk profile run on 2026-12-15 (kept in chat at the person's request; its matrix is restated below). Nothing is added to the approved scope: each test case is one approved acceptance criterion, and its test is named after it (team practice).

Sources: `user-stories.md` (stories, criteria, Deferred Test Dependencies), `srs.md` v1.1 (Testing Strategy, tools), `team-practices.md` (custom methodology: scenario tests first, then code, then unit tests; coverage floors app Python ≥ 80%, browser JS ≥ 65%).

## How to Read This Document

- **Priority:** P0 = criteria of stories carrying a critical risk (score 9); P1 = high risk (score 6); P2 = medium, low or no profiled risk. P0 tests are written first in each epic, and a P0 failure blocks that epic's checkpoint.
- **Level:** Unit + API (time-boundary rules tested as pure functions and through the API), API (pytest + DRF test client), Concurrency (pytest, two threads with separate database connections), Integration (pytest with the database), UI (Playwright, desktop and phone), Release check (fresh clone).
- **Test name:** the scenario test written before the code, named after the criterion; Playwright tests use the criterion text as their title.
- **Deferred:** the thirteen criteria whose test data needs a later story; their test is written when that story is built, and the interim unit test named there covers the rule until then.
- **SRS testing requirements kept:** these checkpoints add no tools and remove none. The SRS Testing Strategy still applies in full: pytest, pytest-django and pytest-cov for the app (Python ≥ 80%), Vitest with V8 coverage for the Alpine.js functions (browser JS ≥ 65%), Playwright for UI flows, the concurrency and OpenAPI contract tests, and `make test` writing all three reports.
- **Regression:** every test below joins the regression suite run by `make test` before every push; every bug fixed later adds a test that would have caught it.

## Risk Profile (summary)

| ID | Risk | Score | Priority | Stories |
|---|---|---|---|---|
| DATA-001 | Offers plus hires exceed openings under simultaneous requests | 9 | Critical | US6.6, US6.7, US6.9, US6.10 |
| TECH-001 | Dhaka/UTC boundary wrong for deadlines or offer expiry | 9 | Critical | US2.4, US6.3, US6.5 |
| SEC-001 | Records reachable outside the caller's role or scope | 9 | Critical | US1.3, US4.9, US5.5, US6.8 |
| DATA-002 | Duplicate applications | 6 | High | US3.2 |
| DATA-003 | Overlapping interviews | 6 | High | US5.2, US5.4 |
| TECH-002 | Invalid or stale pipeline moves | 6 | High | US4.2–US4.8 |
| DATA-004 | Side effects not done together with the move | 6 | High | US5.6, US6.10 |
| SEC-002 | Fake or oversized CVs stored or exposed | 6 | High | US3.3 |
| SEC-003 | Missing CSRF or unescaped output | 6 | High | US1.2, US2.3, US3.1 |
| BUS-001 | Wrong clauses or missed term-change warning | 4 | Medium | US6.1, US6.2 |
| TECH-003 | Weekend edges let interviews through | 4 | Medium | US5.3 |
| BUS-002 | Lost answers or blank screens | 4 | Medium | US2.1, US3.4, US4.1 |
| OPS-001 | One-command start or test fails, or the API contract drifts | 4 | Medium | US1.1 |
| PERF-001 | Unpaged lists or per-row queries (no target set; NFR9 withdrawn) | 2 | Low | US2.1, US4.1 |

## Coverage Summary

| Measure | Value |
|---|---|
| Stories covered | 39 of 39 |
| Acceptance criteria covered | 289 of 289 |
| P0 / P1 / P2 | 73 / 107 / 109 |
| By level | API (pytest) 208, Concurrency 7, Integration (pytest) 4, Release check 5, UI (Playwright) 51, Unit + API 14 |
| Deferred criteria | 13 |

The level is where each criterion's named test is written first. P0 and P1 rules also get unit tests of their pure rule functions after the code (team methodology); those count towards the coverage floors, not as extra criteria.

## Checkpoint QC1: Epic 1 — Foundation, sign-in and job posting

**Passes when:** every non-deferred criterion below has a passing test named after it; `make lint` and `make test` pass with coverage at or above the floors; `openapi.yaml` matches the code.  
**Run first (P0):** AC1.3.1, AC1.3.2, AC1.3.3, AC1.3.4, AC1.3.5.  
**Deferred to a later epic:** AC1.1.1, AC1.1.2, AC1.4.7, AC1.5.1.  
**Criteria:** 42 (P0 5, P1 8, P2 29).

| AC | Story | Priority | Risk | Level | Test name | Deferred |
|---|---|---|---|---|---|---|
| AC1.3.1 | US1.3 | P0 | SEC-001 | API (pytest) | `test_ac1_3_1_no_one_is_signed_in_when_any_staff_api_endpoint_is_called_then_401_wit` | — |
| AC1.3.2 | US1.3 | P0 | SEC-001 | UI (Playwright) | `test_ac1_3_2_a_signed_out_visitor_when_they_open_recruiter_then_they_are_sent_to_th` | — |
| AC1.3.3 | US1.3 | P0 | SEC-001 | API (pytest) | `test_ac1_3_3_a_signed_in_interviewer_when_they_call_a_recruiter_only_endpoint_for_e` | — |
| AC1.3.4 | US1.3 | P0 | SEC-001 | API (pytest) | `test_ac1_3_4_a_signed_in_recruiter_when_they_call_an_interviewer_only_endpoint_then` | — |
| AC1.3.5 | US1.3 | P0 | SEC-001 | API (pytest) | `test_ac1_3_5_an_unexpected_server_error_when_it_happens_then_the_answer_is_500_with` | — |
| AC1.2.1 | US1.2 | P1 | SEC-003 | API (pytest) | `test_ac1_2_1_a_seeded_recruiter_when_they_sign_in_with_the_right_email_and_password` | — |
| AC1.2.2 | US1.2 | P1 | SEC-003 | API (pytest) | `test_ac1_2_2_a_seeded_interviewer_when_they_sign_in_then_they_are_taken_to_my_inter` | — |
| AC1.2.3 | US1.2 | P1 | SEC-003 | API (pytest) | `test_ac1_2_3_a_seeded_user_s_email_with_a_wrong_password_when_sign_in_is_tried_then` | — |
| AC1.2.4 | US1.2 | P1 | SEC-003 | API (pytest) | `test_ac1_2_4_an_unknown_email_when_sign_in_is_tried_then_401_with_the_same_message` | — |
| AC1.2.5 | US1.2 | P1 | SEC-003 | API (pytest) | `test_ac1_2_5_the_sign_in_form_when_it_is_posted_without_a_csrf_token_then_403_and_n` | — |
| AC1.2.6 | US1.2 | P1 | SEC-003 | API (pytest) | `test_ac1_2_6_a_signed_in_user_when_they_sign_out_then_the_session_ends_and_a_later` | — |
| AC1.2.7 | US1.2 | P1 | SEC-003 | Integration (pytest) | `test_ac1_2_7_any_sign_in_attempt_when_the_logs_are_read_then_they_hold_no_password` | — |
| AC1.2.8 | US1.2 | P1 | SEC-003 | Integration (pytest) | `test_ac1_2_8_a_seeded_user_when_the_stored_password_is_read_from_the_database_then` | — |
| AC1.1.1 | US1.1 | P2 | OPS-001 | Release check | `test_ac1_1_1_a_fresh_clone_with_env_copied_from_env_example_when_docker_compose_up` | Deferred until US2.1; meanwhile: Release check that the app and database start, migrations run and the health endpoint answers |
| AC1.1.2 | US1.1 | P2 | OPS-001 | Release check | `test_ac1_1_2_the_app_has_started_for_the_first_time_when_the_database_is_inspected` | Deferred until US6.1; meanwhile: Seed test for the recruiter, two interviewers and published jobs including one with a Bangla title, and that a second run changes nothing |
| AC1.1.3 | US1.1 | P2 | OPS-001 | Release check | `test_ac1_1_3_the_app_has_already_been_seeded_and_a_recruiter_has_edited_a_seeded_jo` | — |
| AC1.1.4 | US1.1 | P2 | OPS-001 | Release check | `test_ac1_1_4_the_parts_are_installed_when_make_test_is_run_then_every_test_runs_and` | — |
| AC1.1.5 | US1.1 | P2 | OPS-001 | Integration (pytest) | `test_ac1_1_5_the_api_when_the_openapi_document_is_regenerated_from_the_code_then_it` | — |
| AC1.1.6 | US1.1 | P2 | OPS-001 | API (pytest) | `test_ac1_1_6_the_database_is_running_when_get_api_v1_health_is_called_then_it_answe` | — |
| AC1.1.7 | US1.1 | P2 | OPS-001 | API (pytest) | `test_ac1_1_7_the_database_is_stopped_when_get_api_v1_health_is_called_then_it_answe` | — |
| AC1.1.8 | US1.1 | P2 | OPS-001 | Release check | `test_ac1_1_8_a_fresh_clone_when_the_readme_is_followed_then_it_explains_how_to_star` | — |
| AC1.4.1 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_1_a_signed_in_recruiter_when_they_create_a_job_with_title_description_de` | — |
| AC1.4.2 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_2_the_create_form_when_openings_is_0_then_422_naming_openings` | — |
| AC1.4.3 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_3_the_create_form_when_the_minimum_salary_is_above_the_maximum_then_422` | — |
| AC1.4.4 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_4_the_create_form_when_employment_type_is_anything_other_than_permanent` | — |
| AC1.4.5 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_5_a_bangla_title_of_exactly_150_characters_when_the_job_is_saved_then_it` | — |
| AC1.4.6 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_6_a_title_of_151_characters_when_the_job_is_saved_then_422_naming_title` | — |
| AC1.4.7 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_7_a_draft_job_when_a_job_seeker_opens_its_public_page_or_searches_for_it` | Deferred until US2.3; meanwhile: Unit test that the public-visible job query excludes Draft jobs |
| AC1.4.8 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_8_a_draft_job_when_the_recruiter_edits_its_title_description_and_salary` | — |
| AC1.4.9 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_9_a_job_edit_with_a_description_of_exactly_10_000_characters_when_saved` | — |
| AC1.4.10 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_10_a_job_edit_with_a_description_of_10_001_characters_when_saved_then_422` | — |
| AC1.4.11 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_11_a_job_edit_with_a_department_of_101_characters_when_saved_then_422_nam` | — |
| AC1.4.12 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_12_a_job_edit_with_a_location_of_101_characters_when_saved_then_422_namin` | — |
| AC1.4.13 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_13_an_interviewer_when_they_try_to_edit_a_job_then_403_and_the_job_is_unc` | — |
| AC1.4.14 | US1.4 | P2 | — | UI (Playwright) | `test_ac1_4_14_25_jobs_when_the_recruiter_lists_jobs_with_the_default_page_size_of_20` | — |
| AC1.4.15 | US1.4 | P2 | — | API (pytest) | `test_ac1_4_15_a_page_size_of_101_when_the_recruiter_lists_jobs_then_422_naming_page` | — |
| AC1.4.16 | US1.4 | P2 | — | UI (Playwright) | `test_ac1_4_16_no_jobs_exist_when_the_recruiter_opens_the_jobs_panel_then_a_no_jobs_y` | — |
| AC1.5.1 | US1.5 | P2 | — | API (pytest) | `test_ac1_5_1_a_draft_job_with_deadline_14_june_today_when_the_recruiter_publishes_i` | Deferred until US2.1; meanwhile: API test that publishing sets Published and the published time, and unit test that the public-visible job query includes it |
| AC1.5.2 | US1.5 | P2 | — | API (pytest) | `test_ac1_5_2_a_draft_job_with_deadline_13_june_yesterday_when_the_recruiter_publish` | — |
| AC1.5.3 | US1.5 | P2 | — | API (pytest) | `test_ac1_5_3_a_published_job_when_the_recruiter_changes_its_deadline_to_a_past_date` | — |
| AC1.5.4 | US1.5 | P2 | — | API (pytest) | `test_ac1_5_4_a_published_job_when_the_recruiter_publishes_it_again_then_409_and_not` | — |
| AC1.5.5 | US1.5 | P2 | — | API (pytest) | `test_ac1_5_5_a_signed_in_interviewer_when_they_try_to_publish_a_job_then_403_and_it` | — |

## Checkpoint QC2: Epic 2 — Public job pages that look after themselves

**Passes when:** every non-deferred criterion below has a passing test named after it; `make lint` and `make test` pass with coverage at or above the floors; `openapi.yaml` matches the code.  
**Run first (P0):** AC2.4.1, AC2.4.2, AC2.4.3, AC2.4.4, AC2.4.5.  
**Deferred to a later epic:** AC2.3.5, AC2.4.5, AC2.5.3.  
**Criteria:** 38 (P0 5, P1 8, P2 25).

| AC | Story | Priority | Risk | Level | Test name | Deferred |
|---|---|---|---|---|---|---|
| AC2.4.1 | US2.4 | P0 | TECH-001 | Unit + API | `test_ac2_4_1_a_job_with_deadline_14_june_when_an_application_arrives_at_23_59_59_dh` | — |
| AC2.4.2 | US2.4 | P0 | TECH-001 | Unit + API | `test_ac2_4_2_the_same_job_when_an_application_arrives_at_00_00_00_dhaka_time_on_15` | — |
| AC2.4.3 | US2.4 | P0 | TECH-001 | Unit + API | `test_ac2_4_3_the_same_job_when_it_is_read_at_17_59_utc_on_14_june_then_it_is_shown` | — |
| AC2.4.4 | US2.4 | P0 | TECH-001 | Unit + API | `test_ac2_4_4_no_background_job_has_run_when_the_job_is_read_after_the_deadline_inst` | — |
| AC2.4.5 | US2.4 | P0 | TECH-001 | API (pytest) | `test_ac2_4_5_a_job_that_has_closed_at_its_deadline_with_applicants_in_the_pipeline` | Deferred until US4.2; meanwhile: Unit test that closing never blocks a move |
| AC2.3.1 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_1_a_search_with_filters_sort_and_page_when_the_link_is_copied_and_opened` | — |
| AC2.3.2 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_2_a_search_results_page_when_it_is_reloaded_then_the_filters_stay_filled` | — |
| AC2.3.3 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_3_an_open_job_when_its_page_is_opened_then_all_its_details_and_the_apply` | — |
| AC2.3.4 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_4_a_closed_job_when_its_page_is_opened_then_a_notice_at_the_top_says_it` | — |
| AC2.3.5 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_5_a_full_job_hired_equals_openings_when_its_page_is_opened_then_a_notice` | Deferred until US6.9; meanwhile: Unit test of the job-open rule with hired = openings |
| AC2.3.6 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_6_a_closed_job_s_page_when_the_notice_is_read_then_its_meaning_is_given` | — |
| AC2.3.7 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_7_a_job_description_containing_script_alert_1_script_when_its_page_is_op` | — |
| AC2.3.8 | US2.3 | P1 | SEC-003 | UI (Playwright) | `test_ac2_3_8_an_unknown_or_draft_job_id_when_its_page_is_opened_then_a_404_page_wit` | — |
| AC2.1.1 | US2.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac2_1_1_published_open_jobs_when_the_job_list_is_opened_then_only_published_op` | — |
| AC2.1.2 | US2.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac2_1_2_25_open_jobs_and_the_default_page_size_of_20_when_page_2_is_requested` | — |
| AC2.1.3 | US2.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac2_1_3_a_page_size_of_101_above_the_maximum_of_100_when_the_list_is_requested` | — |
| AC2.1.4 | US2.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac2_1_4_page_0_when_the_list_is_requested_then_422_naming_page` | — |
| AC2.1.5 | US2.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac2_1_5_no_open_jobs_when_the_list_is_opened_then_an_empty_state_message_is_sh` | — |
| AC2.1.6 | US2.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac2_1_6_a_360_px_wide_screen_when_the_list_is_opened_then_every_job_s_title_lo` | — |
| AC2.1.7 | US2.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac2_1_7_a_keyboard_user_when_they_tab_through_the_list_then_every_job_link_and` | — |
| AC2.1.8 | US2.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac2_1_8_javascript_is_turned_off_in_the_browser_when_the_job_list_is_opened_th` | — |
| AC2.1.9 | US2.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac2_1_9_the_server_answers_500_when_the_list_is_requested_then_an_error_page_w` | — |
| AC2.1.10 | US2.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac2_1_10_published_jobs_with_the_same_published_time_when_the_list_is_opened_th` | — |
| AC2.2.1 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_1_jobs_in_several_departments_when_the_job_seeker_filters_by_department` | — |
| AC2.2.2 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_2_a_job_with_salary_40_000_60_000_bdt_when_the_search_range_is_55_000_80` | — |
| AC2.2.3 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_3_the_same_job_when_the_search_range_is_61_000_80_000_then_the_job_is_no` | — |
| AC2.2.4 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_4_a_job_titled_in_bangla_when_the_job_seeker_searches_a_bangla_word_from` | — |
| AC2.2.5 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_5_an_english_job_title_when_the_keyword_differs_only_in_letter_case_then` | — |
| AC2.2.6 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_6_the_keyword_or_1_1_when_searched_then_it_is_treated_as_plain_text_no_e` | — |
| AC2.2.7 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_7_a_minimum_salary_above_the_maximum_when_searched_then_422_naming_the_s` | — |
| AC2.2.8 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_8_an_unknown_employment_type_when_searched_then_422_naming_employment_ty` | — |
| AC2.2.9 | US2.2 | P2 | — | API (pytest) | `test_ac2_2_9_a_keyword_of_101_characters_when_searched_then_422_naming_the_keyword` | — |
| AC2.5.1 | US2.5 | P2 | — | API (pytest) | `test_ac2_5_1_a_job_closed_at_its_deadline_with_2_openings_and_0_hired_when_the_recr` | — |
| AC2.5.2 | US2.5 | P2 | — | API (pytest) | `test_ac2_5_2_the_same_job_when_it_is_reopened_with_deadline_13_june_past_then_422_n` | — |
| AC2.5.3 | US2.5 | P2 | — | API (pytest) | `test_ac2_5_3_a_job_with_1_opening_and_1_hired_when_the_recruiter_tries_to_reopen_it` | Deferred until US6.9; meanwhile: Unit test of the reopen rule with hired = openings |
| AC2.5.4 | US2.5 | P2 | — | API (pytest) | `test_ac2_5_4_a_job_reopened_today_when_a_job_seeker_applies_before_the_new_deadline` | — |
| AC2.5.5 | US2.5 | P2 | — | API (pytest) | `test_ac2_5_5_an_interviewer_when_they_call_reopen_then_403` | — |
| AC2.5.6 | US2.5 | P2 | — | API (pytest) | `test_ac2_5_6_a_closed_job_when_it_is_reopened_then_the_reopening_is_recorded_in_the` | — |

## Checkpoint QC3: Epic 3 — Apply once with a real CV

**Passes when:** every non-deferred criterion below has a passing test named after it; `make lint` and `make test` pass with coverage at or above the floors; `openapi.yaml` matches the code.  
**Run first (P0):** none in this epic.  
**Deferred to a later epic:** AC3.2.2, AC3.2.3.  
**Criteria:** 31 (P0 0, P1 24, P2 7).

| AC | Story | Priority | Risk | Level | Test name | Deferred |
|---|---|---|---|---|---|---|
| AC3.1.1 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_1_an_open_job_when_a_job_seeker_submits_a_full_name_an_email_and_a_real` | — |
| AC3.1.2 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_2_the_job_s_salary_40_000_60_000_and_type_permanent_when_the_application` | — |
| AC3.1.3 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_3_the_snapshot_was_taken_when_the_recruiter_later_changes_the_job_s_sala` | — |
| AC3.1.4 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_4_a_bangla_full_name_when_the_application_is_saved_and_shown_to_the_recr` | — |
| AC3.1.5 | US3.1 | P1 | SEC-003 | UI (Playwright) | `test_ac3_1_5_the_apply_form_when_it_is_inspected_then_it_asks_only_for_full_name_em` | — |
| AC3.1.6 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_6_an_empty_full_name_when_submitted_then_422_naming_full_name` | — |
| AC3.1.7 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_7_a_full_name_of_151_characters_when_submitted_then_422_naming_full_name` | — |
| AC3.1.8 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_8_an_email_without_an_when_submitted_then_422_naming_email` | — |
| AC3.1.9 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_9_the_apply_request_has_no_csrf_token_when_submitted_then_403_and_no_app` | — |
| AC3.1.10 | US3.1 | P1 | SEC-003 | API (pytest) | `test_ac3_1_10_an_email_of_255_characters_when_submitted_then_422_naming_email` | — |
| AC3.2.1 | US3.2 | P1 | DATA-002 | API (pytest) | `test_ac3_2_1_an_application_from_nusrat_example_com_when_nusrat_example_com_differe` | — |
| AC3.2.2 | US3.2 | P1 | DATA-002 | API (pytest) | `test_ac3_2_2_an_applicant_who_was_rejected_when_they_apply_to_the_same_job_again_th` | Deferred until US4.4; meanwhile: Database uniqueness test with an application set to Rejected directly |
| AC3.2.3 | US3.2 | P1 | DATA-002 | API (pytest) | `test_ac3_2_3_an_applicant_who_withdrew_when_they_apply_to_the_same_job_again_then_4` | Deferred until US4.5; meanwhile: Database uniqueness test with an application set to Withdrawn directly |
| AC3.2.4 | US3.2 | P1 | DATA-002 | API (pytest) | `test_ac3_2_4_an_application_to_job_a_when_the_same_person_applies_to_job_b_then_it` | — |
| AC3.2.5 | US3.2 | P1 | DATA-002 | Concurrency | `test_ac3_2_5_two_identical_applications_arriving_at_the_same_moment_when_both_are_p` | — |
| AC3.2.6 | US3.2 | P1 | DATA-002 | API (pytest) | `test_ac3_2_6_a_refused_duplicate_when_the_cv_storage_is_checked_then_no_file_was_le` | — |
| AC3.3.1 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_1_a_real_docx_cv_when_submitted_then_it_is_accepted` | — |
| AC3.3.2 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_2_a_png_image_renamed_to_cv_pdf_when_submitted_then_422_naming_cv` | — |
| AC3.3.3 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_3_a_text_file_that_starts_with_pdf_but_is_not_a_pdf_when_submitted_then` | — |
| AC3.3.4 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_4_an_xlsx_file_renamed_to_cv_docx_when_submitted_then_422_naming_cv` | — |
| AC3.3.5 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_5_an_empty_file_when_submitted_then_422_naming_cv` | — |
| AC3.3.6 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_6_a_pdf_of_exactly_5_1024_1024_bytes_when_submitted_then_it_is_accepted` | — |
| AC3.3.7 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_7_a_pdf_of_5_1024_1024_1_bytes_when_submitted_then_422_naming_cv` | — |
| AC3.3.8 | US3.3 | P1 | SEC-002 | API (pytest) | `test_ac3_3_8_an_accepted_cv_when_the_public_site_is_searched_for_its_file_then_it_c` | — |
| AC3.4.1 | US3.4 | P2 | BUS-002 | UI (Playwright) | `test_ac3_4_1_a_6_mb_file_chosen_in_the_browser_when_the_form_is_submitted_then_a_me` | — |
| AC3.4.2 | US3.4 | P2 | BUS-002 | UI (Playwright) | `test_ac3_4_2_a_jpg_file_chosen_when_the_form_is_submitted_then_a_message_beside_the` | — |
| AC3.4.3 | US3.4 | P2 | BUS-002 | UI (Playwright) | `test_ac3_4_3_the_server_refuses_the_cv_a_renamed_file_passed_the_browser_check_when` | — |
| AC3.4.4 | US3.4 | P2 | BUS-002 | API (pytest) | `test_ac3_4_4_the_server_answers_409_for_a_duplicate_when_the_error_returns_then_the` | — |
| AC3.4.5 | US3.4 | P2 | BUS-002 | UI (Playwright) | `test_ac3_4_5_an_error_message_when_a_keyboard_user_is_on_the_form_then_focus_moves` | — |
| AC3.4.6 | US3.4 | P2 | BUS-002 | UI (Playwright) | `test_ac3_4_6_a_successful_application_when_it_completes_then_a_confirmation_is_show` | — |
| AC3.4.7 | US3.4 | P2 | BUS-002 | UI (Playwright) | `test_ac3_4_7_the_form_is_being_sent_when_the_job_seeker_waits_then_the_submit_butto` | — |

## Checkpoint QC4: Epic 4 — Applicant pipeline and recruiter screen

**Passes when:** every non-deferred criterion below has a passing test named after it; `make lint` and `make test` pass with coverage at or above the floors; `openapi.yaml` matches the code.  
**Run first (P0):** AC4.9.1, AC4.9.2, AC4.9.3, AC4.9.4, AC4.9.5.  
**Deferred to a later epic:** AC4.3.6, AC4.4.2, AC4.6.5, AC4.6.6.  
**Criteria:** 60 (P0 5, P1 42, P2 13).

| AC | Story | Priority | Risk | Level | Test name | Deferred |
|---|---|---|---|---|---|---|
| AC4.9.1 | US4.9 | P0 | SEC-001 | API (pytest) | `test_ac4_9_1_a_signed_in_recruiter_when_they_open_an_applicant_s_cv_then_the_file_d` | — |
| AC4.9.2 | US4.9 | P0 | SEC-001 | API (pytest) | `test_ac4_9_2_no_one_is_signed_in_when_the_cv_endpoint_is_called_then_401` | — |
| AC4.9.3 | US4.9 | P0 | SEC-001 | API (pytest) | `test_ac4_9_3_a_signed_in_interviewer_when_the_cv_endpoint_is_called_then_403` | — |
| AC4.9.4 | US4.9 | P0 | SEC-001 | API (pytest) | `test_ac4_9_4_an_unknown_application_id_when_the_cv_is_requested_then_404` | — |
| AC4.9.5 | US4.9 | P0 | SEC-001 | API (pytest) | `test_ac4_9_5_the_stored_file_name_when_inspected_then_it_is_a_generated_name_not_th` | — |
| AC4.2.1 | US4.2 | P1 | TECH-002 | API (pytest) | `test_ac4_2_1_an_applicant_at_applied_when_the_recruiter_moves_them_to_screening_the` | — |
| AC4.2.2 | US4.2 | P1 | TECH-002 | API (pytest) | `test_ac4_2_2_an_applicant_at_screening_when_moved_to_interview_then_the_step_is_int` | — |
| AC4.2.3 | US4.2 | P1 | TECH-002 | API (pytest) | `test_ac4_2_3_an_applicant_at_applied_when_moved_straight_to_interview_skipping_scre` | — |
| AC4.2.4 | US4.2 | P1 | TECH-002 | API (pytest) | `test_ac4_2_4_an_applicant_at_applied_when_moved_to_hired_then_409_and_the_step_stay` | — |
| AC4.2.5 | US4.2 | P1 | TECH-002 | API (pytest) | `test_ac4_2_5_a_forward_move_when_it_succeeds_then_no_reason_is_required` | — |
| AC4.2.6 | US4.2 | P1 | TECH-002 | API (pytest) | `test_ac4_2_6_a_forward_move_with_an_optional_reason_when_it_succeeds_then_the_reaso` | — |
| AC4.3.1 | US4.3 | P1 | TECH-002 | API (pytest) | `test_ac4_3_1_an_applicant_at_screening_when_moved_back_to_applied_with_a_reason_the` | — |
| AC4.3.2 | US4.3 | P1 | TECH-002 | API (pytest) | `test_ac4_3_2_an_applicant_at_screening_when_moved_back_to_applied_without_a_reason` | — |
| AC4.3.3 | US4.3 | P1 | TECH-002 | API (pytest) | `test_ac4_3_3_an_applicant_at_interview_when_moved_back_two_steps_to_applied_then_40` | — |
| AC4.3.4 | US4.3 | P1 | TECH-002 | API (pytest) | `test_ac4_3_4_a_reason_of_501_characters_when_the_back_move_is_sent_then_422_naming` | — |
| AC4.3.5 | US4.3 | P1 | TECH-002 | API (pytest) | `test_ac4_3_5_a_bangla_reason_when_the_move_succeeds_then_the_history_shows_the_reas` | — |
| AC4.3.6 | US4.3 | P1 | TECH-002 | API (pytest) | `test_ac4_3_6_an_applicant_at_interview_with_a_scheduled_interview_when_moved_back_t` | Deferred until US5.1; meanwhile: Unit test that leaving Interview selects every Scheduled interview for cancellation; the back-move case itself is tested when US5.1 is built |
| AC4.4.1 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_1_an_applicant_at_applied_screening_or_interview_when_the_recruiter_reje` | — |
| AC4.4.2 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_2_an_applicant_at_offer_when_the_recruiter_rejects_them_then_the_step_is` | Deferred until US5.6; meanwhile: Unit test of `allowed_moves` from Offer |
| AC4.4.3 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_3_an_applicant_rejected_from_screening_when_the_recruiter_undoes_the_rej` | — |
| AC4.4.4 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_4_an_applicant_rejected_from_screening_when_the_undo_targets_interview_i` | — |
| AC4.4.5 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_5_a_rejected_applicant_when_the_undo_is_sent_without_a_reason_then_422_n` | — |
| AC4.4.6 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_6_an_applicant_at_hired_when_the_recruiter_tries_to_reject_them_then_409` | — |
| AC4.4.7 | US4.4 | P1 | TECH-002 | API (pytest) | `test_ac4_4_7_a_rejected_applicant_when_they_are_moved_anywhere_other_than_back_to_t` | — |
| AC4.5.1 | US4.5 | P1 | TECH-002 | API (pytest) | `test_ac4_5_1_an_applicant_at_any_active_step_when_the_recruiter_records_a_withdrawa` | — |
| AC4.5.2 | US4.5 | P1 | TECH-002 | API (pytest) | `test_ac4_5_2_the_same_move_without_a_reason_when_sent_then_422_naming_reason` | — |
| AC4.5.3 | US4.5 | P1 | TECH-002 | API (pytest) | `test_ac4_5_3_a_withdrawn_applicant_when_any_move_is_tried_then_409_and_the_step_sta` | — |
| AC4.5.4 | US4.5 | P1 | TECH-002 | API (pytest) | `test_ac4_5_4_a_rejected_applicant_when_a_withdrawal_is_recorded_then_409_only_activ` | — |
| AC4.5.5 | US4.5 | P1 | TECH-002 | API (pytest) | `test_ac4_5_5_a_withdrawal_when_the_history_is_read_then_it_shows_who_recorded_it_wh` | — |
| AC4.6.1 | US4.6 | P1 | TECH-002 | API (pytest) | `test_ac4_6_1_any_move_not_in_the_allowed_list_when_sent_then_409_with_the_current_s` | — |
| AC4.6.2 | US4.6 | P1 | TECH-002 | API (pytest) | `test_ac4_6_2_an_unknown_target_step_when_sent_then_422_naming_to_step` | — |
| AC4.6.3 | US4.6 | P1 | TECH-002 | API (pytest) | `test_ac4_6_3_a_refused_move_when_the_applicant_is_read_again_then_nothing_about_the` | — |
| AC4.6.4 | US4.6 | P1 | TECH-002 | UI (Playwright) | `test_ac4_6_4_a_refused_move_in_the_recruiter_screen_when_the_message_is_shown_then` | — |
| AC4.6.5 | US4.6 | P1 | TECH-002 | API (pytest) | `test_ac4_6_5_an_applicant_at_interview_with_no_completed_interview_when_moved_to_of` | Deferred until US5.6; meanwhile: Refusal tested in Epic 4; success in AC5.6.1 |
| AC4.6.6 | US4.6 | P1 | TECH-002 | API (pytest) | `test_ac4_6_6_an_applicant_at_offer_with_no_accepted_offer_when_moved_to_hired_then` | Deferred until US6.9; meanwhile: Refusal tested in Epic 4; success in AC6.9.1 |
| AC4.7.1 | US4.7 | P1 | TECH-002 | API (pytest) | `test_ac4_7_1_three_moves_on_an_applicant_when_the_history_is_opened_then_it_lists_a` | — |
| AC4.7.2 | US4.7 | P1 | TECH-002 | API (pytest) | `test_ac4_7_2_a_move_when_its_time_is_stored_then_it_is_stored_in_utc_and_shown_in_d` | — |
| AC4.7.3 | US4.7 | P1 | TECH-002 | API (pytest) | `test_ac4_7_3_the_api_when_an_update_or_delete_of_a_history_entry_is_attempted_then` | — |
| AC4.7.4 | US4.7 | P1 | TECH-002 | Integration (pytest) | `test_ac4_7_4_the_model_when_code_tries_to_edit_or_delete_a_saved_history_entry_then` | — |
| AC4.7.5 | US4.7 | P1 | TECH-002 | API (pytest) | `test_ac4_7_5_an_interviewer_when_they_request_an_applicant_s_history_then_403` | — |
| AC4.7.6 | US4.7 | P1 | TECH-002 | API (pytest) | `test_ac4_7_6_an_applicant_with_more_history_entries_than_one_page_when_the_history` | — |
| AC4.7.7 | US4.7 | P1 | TECH-002 | API (pytest) | `test_ac4_7_7_an_applicant_with_no_moves_yet_when_the_history_is_opened_then_it_says` | — |
| AC4.8.1 | US4.8 | P1 | TECH-002 | Concurrency | `test_ac4_8_1_an_applicant_at_screening_seen_by_two_recruiters_when_both_send_a_move` | — |
| AC4.8.2 | US4.8 | P1 | TECH-002 | API (pytest) | `test_ac4_8_2_the_stale_request_answered_409_when_its_body_is_read_then_it_gives_the` | — |
| AC4.8.3 | US4.8 | P1 | TECH-002 | API (pytest) | `test_ac4_8_3_the_two_requests_when_the_history_is_read_then_exactly_one_move_is_rec` | — |
| AC4.8.4 | US4.8 | P1 | TECH-002 | API (pytest) | `test_ac4_8_4_a_move_sent_with_an_older_version_when_processed_then_409_even_if_the` | — |
| AC4.8.5 | US4.8 | P1 | TECH-002 | Concurrency | `test_ac4_8_5_a_database_deadlock_or_lock_timeout_during_a_move_when_it_happens_then` | — |
| AC4.1.1 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_1_applicants_on_several_jobs_when_the_recruiter_opens_the_applicants_pan` | — |
| AC4.1.2 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_2_applicants_at_several_steps_when_the_panel_is_opened_then_the_count_fo` | — |
| AC4.1.3 | US4.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac4_1_3_a_filter_by_job_and_step_when_applied_then_only_matching_applicants_ar` | — |
| AC4.1.4 | US4.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac4_1_4_a_sort_by_applied_date_when_chosen_then_the_order_is_by_that_date_with` | — |
| AC4.1.5 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_5_an_applicant_at_screening_when_their_row_is_shown_then_only_the_moves` | — |
| AC4.1.6 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_6_an_applicant_at_hired_or_withdrawn_when_their_row_is_shown_then_no_mov` | — |
| AC4.1.7 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_7_no_applicants_match_the_filter_when_the_panel_is_shown_then_an_empty_s` | — |
| AC4.1.8 | US4.1 | P2 | PERF-001, BUS-002 | API (pytest) | `test_ac4_1_8_a_page_size_of_101_when_the_applicants_list_is_requested_then_422_nami` | — |
| AC4.1.9 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_9_more_applicants_than_one_page_when_the_recruiter_moves_to_the_next_pag` | — |
| AC4.1.10 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_10_a_move_dialog_is_sending_when_the_recruiter_waits_then_the_dialog_show` | — |
| AC4.1.11 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_11_the_server_answers_500_to_a_move_when_the_error_returns_then_the_dialo` | — |
| AC4.1.12 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_12_the_applicants_panel_is_loading_after_a_filter_change_when_the_recruit` | — |
| AC4.1.13 | US4.1 | P2 | PERF-001, BUS-002 | UI (Playwright) | `test_ac4_1_13_the_server_answers_500_when_the_applicants_panel_loads_when_it_is_show` | — |

## Checkpoint QC5: Epic 5 — Interviews that never clash

**Passes when:** every non-deferred criterion below has a passing test named after it; `make lint` and `make test` pass with coverage at or above the floors; `openapi.yaml` matches the code.  
**Run first (P0):** AC5.5.1, AC5.5.2, AC5.5.3, AC5.5.4, AC5.5.5, AC5.5.6, AC5.5.7, AC5.5.8, AC5.5.9, AC5.5.10, AC5.5.11, AC5.5.12.  
**Deferred to a later epic:** none.  
**Criteria:** 51 (P0 12, P1 25, P2 14).

| AC | Story | Priority | Risk | Level | Test name | Deferred |
|---|---|---|---|---|---|---|
| AC5.5.1 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_1_farhana_with_two_interviews_and_another_interviewer_with_one_when_farh` | — |
| AC5.5.2 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_2_another_interviewer_s_interview_id_when_farhana_requests_it_then_404` | — |
| AC5.5.3 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_3_an_interview_ending_11_00_when_farhana_marks_it_completed_at_10_59_the` | — |
| AC5.5.4 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_4_the_same_interview_when_farhana_marks_it_completed_at_11_00_with_a_not` | — |
| AC5.5.5 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_5_a_note_of_1_001_characters_when_completing_then_422_naming_note` | — |
| AC5.5.6 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_6_a_cancelled_interview_when_farhana_tries_to_complete_it_then_409` | — |
| AC5.5.7 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_7_farhana_signed_in_when_she_calls_any_pipeline_move_then_403` | — |
| AC5.5.8 | US5.5 | P0 | SEC-001 | UI (Playwright) | `test_ac5_5_8_my_interviews_on_a_360_px_screen_when_opened_then_every_interview_and` | — |
| AC5.5.9 | US5.5 | P0 | SEC-001 | UI (Playwright) | `test_ac5_5_9_farhana_has_no_interviews_when_she_opens_my_interviews_then_an_empty_s` | — |
| AC5.5.10 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_10_more_of_her_interviews_than_one_page_when_she_opens_my_interviews_then` | — |
| AC5.5.11 | US5.5 | P0 | SEC-001 | API (pytest) | `test_ac5_5_11_a_page_size_of_101_when_my_interviews_is_requested_then_422_naming_pag` | — |
| AC5.5.12 | US5.5 | P0 | SEC-001 | UI (Playwright) | `test_ac5_5_12_the_server_answers_500_when_my_interviews_loads_when_it_is_shown_then` | — |
| AC5.2.1 | US5.2 | P1 | DATA-003 | API (pytest) | `test_ac5_2_1_farhana_booked_10_00_11_00_when_she_is_booked_11_00_12_00_then_it_is_a` | — |
| AC5.2.2 | US5.2 | P1 | DATA-003 | API (pytest) | `test_ac5_2_2_farhana_booked_10_00_11_00_when_she_is_booked_10_30_11_30_then_409_nam` | — |
| AC5.2.3 | US5.2 | P1 | DATA-003 | API (pytest) | `test_ac5_2_3_an_applicant_booked_10_00_11_00_when_another_interview_for_the_same_ap` | — |
| AC5.2.4 | US5.2 | P1 | DATA-003 | API (pytest) | `test_ac5_2_4_an_applicant_who_applied_to_two_jobs_with_the_same_email_in_different` | — |
| AC5.2.5 | US5.2 | P1 | DATA-003 | API (pytest) | `test_ac5_2_5_a_cancelled_interview_10_00_11_00_when_the_same_slot_is_booked_again_t` | — |
| AC5.2.6 | US5.2 | P1 | DATA-003 | Concurrency | `test_ac5_2_6_two_clashing_bookings_submitted_at_the_same_moment_when_both_are_proce` | — |
| AC5.4.1 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_1_a_scheduled_interview_when_the_recruiter_moves_it_to_a_free_working_da` | — |
| AC5.4.2 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_2_an_interview_10_00_11_00_and_another_for_the_same_interviewer_11_00_12` | — |
| AC5.4.3 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_3_an_interview_10_00_11_00_when_it_is_rescheduled_to_10_30_11_30_with_no` | — |
| AC5.4.4 | US5.4 | P1 | DATA-003 | Unit + API | `test_ac5_4_4_a_reschedule_to_friday_10_00_11_00_when_sent_then_422_naming_starts_at` | — |
| AC5.4.5 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_5_a_scheduled_interview_when_it_is_rescheduled_to_another_interviewer_wh` | — |
| AC5.4.6 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_6_a_scheduled_interview_when_the_recruiter_cancels_it_without_a_reason_t` | — |
| AC5.4.7 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_7_a_scheduled_interview_when_the_recruiter_cancels_it_with_a_reason_then` | — |
| AC5.4.8 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_8_a_cancel_reason_of_501_characters_when_sent_then_422_naming_reason` | — |
| AC5.4.9 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_9_an_interviewer_when_they_try_to_cancel_or_reschedule_then_403` | — |
| AC5.4.10 | US5.4 | P1 | DATA-003 | API (pytest) | `test_ac5_4_10_a_completed_or_cancelled_interview_when_a_reschedule_or_cancel_is_trie` | — |
| AC5.4.11 | US5.4 | P1 | DATA-003 | UI (Playwright) | `test_ac5_4_11_no_interviews_are_scheduled_when_the_recruiter_opens_the_interviews_pa` | — |
| AC5.4.12 | US5.4 | P1 | DATA-003 | UI (Playwright) | `test_ac5_4_12_the_interviews_panel_is_loading_when_the_recruiter_waits_then_a_loadin` | — |
| AC5.4.13 | US5.4 | P1 | DATA-003 | UI (Playwright) | `test_ac5_4_13_the_server_answers_500_when_the_interviews_panel_loads_when_it_is_show` | — |
| AC5.6.1 | US5.6 | P1 | DATA-004 | API (pytest) | `test_ac5_6_1_an_applicant_at_interview_with_one_completed_interview_when_moved_to_o` | — |
| AC5.6.2 | US5.6 | P1 | DATA-004 | API (pytest) | `test_ac5_6_2_an_applicant_at_interview_with_only_a_cancelled_interview_when_moved_t` | — |
| AC5.6.3 | US5.6 | P1 | DATA-004 | API (pytest) | `test_ac5_6_3_an_applicant_at_interview_with_a_completed_and_a_scheduled_interview_w` | — |
| AC5.6.4 | US5.6 | P1 | DATA-004 | API (pytest) | `test_ac5_6_4_an_applicant_at_interview_with_a_scheduled_interview_when_rejected_the` | — |
| AC5.6.5 | US5.6 | P1 | DATA-004 | API (pytest) | `test_ac5_6_5_an_applicant_at_interview_with_a_scheduled_interview_when_a_withdrawal` | — |
| AC5.6.6 | US5.6 | P1 | DATA-004 | API (pytest) | `test_ac5_6_6_a_completed_interview_when_the_applicant_leaves_interview_then_the_com` | — |
| AC5.1.1 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_1_an_applicant_at_interview_when_the_recruiter_schedules_monday_15_june` | — |
| AC5.1.2 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_2_an_applicant_at_screening_when_an_interview_is_scheduled_then_409_the` | — |
| AC5.1.3 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_3_an_end_time_equal_to_or_before_the_start_time_when_scheduled_then_422` | — |
| AC5.1.4 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_4_a_user_who_is_not_an_interviewer_chosen_as_the_interviewer_when_schedu` | — |
| AC5.1.5 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_5_an_interviewer_calling_the_schedule_endpoint_when_sent_then_403` | — |
| AC5.1.6 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_6_more_interviews_than_one_page_when_the_recruiter_lists_interviews_then` | — |
| AC5.1.7 | US5.1 | P2 | — | API (pytest) | `test_ac5_1_7_a_page_size_of_101_when_the_interviews_list_is_requested_then_422_nami` | — |
| AC5.3.1 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_1_a_booking_thursday_23_30_to_friday_00_30_dhaka_time_when_scheduled_the` | — |
| AC5.3.2 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_2_a_booking_sunday_10_00_11_00_when_scheduled_then_it_is_accepted` | — |
| AC5.3.3 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_3_a_booking_saturday_23_00_23_59_dhaka_time_saturday_17_00_utc_when_sche` | — |
| AC5.3.4 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_4_a_booking_thursday_22_00_23_59_when_scheduled_then_it_is_accepted` | — |
| AC5.3.5 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_5_a_booking_friday_10_00_11_00_when_scheduled_then_422_naming_starts_at` | — |
| AC5.3.6 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_6_a_booking_thursday_23_00_to_friday_00_00_exactly_when_scheduled_then_i` | — |
| AC5.3.7 | US5.3 | P2 | TECH-003 | Unit + API | `test_ac5_3_7_a_booking_saturday_23_30_to_sunday_00_30_when_scheduled_then_422_namin` | — |

## Checkpoint QC6: Epic 6 — Offer letters with the right terms

**Passes when:** every non-deferred criterion below has a passing test named after it; `make lint` and `make test` pass with coverage at or above the floors; `openapi.yaml` matches the code.  
**Run first (P0):** AC6.3.1, AC6.3.2, AC6.3.3, AC6.3.4, AC6.3.5, AC6.3.6, AC6.5.1, AC6.5.2, AC6.5.3, AC6.5.4, AC6.5.5, AC6.6.1, AC6.6.2, AC6.6.3, AC6.6.4, AC6.6.5, AC6.6.6, AC6.6.7, AC6.7.1, AC6.7.2, AC6.7.3, AC6.7.4, AC6.7.5, AC6.7.6, AC6.8.1, AC6.8.2, AC6.8.3, AC6.8.4, AC6.8.5, AC6.8.6, AC6.8.7, AC6.8.8, AC6.9.1, AC6.9.2, AC6.9.3, AC6.9.4, AC6.9.5, AC6.9.6, AC6.10.1, AC6.10.2, AC6.10.3, AC6.10.4, AC6.10.5, AC6.10.6, AC6.10.7, AC6.10.8.  
**Deferred to a later epic:** none.  
**Criteria:** 67 (P0 46, P1 0, P2 21).

| AC | Story | Priority | Risk | Level | Test name | Deferred |
|---|---|---|---|---|---|---|
| AC6.3.1 | US6.3 | P0 | TECH-001 | API (pytest) | `test_ac6_3_1_today_is_14_june_when_the_recruiter_sends_an_offer_expiring_13_june_th` | — |
| AC6.3.2 | US6.3 | P0 | TECH-001 | API (pytest) | `test_ac6_3_2_today_is_14_june_when_the_offer_expires_14_june_then_it_is_sent` | — |
| AC6.3.3 | US6.3 | P0 | TECH-001 | API (pytest) | `test_ac6_3_3_a_sent_offer_when_the_recruiter_sends_it_again_then_409` | — |
| AC6.3.4 | US6.3 | P0 | TECH-001 | API (pytest) | `test_ac6_3_4_a_draft_offer_when_the_recruiter_changes_its_expiry_date_then_the_chan` | — |
| AC6.3.5 | US6.3 | P0 | TECH-001 | API (pytest) | `test_ac6_3_5_a_sent_offer_when_the_recruiter_changes_its_expiry_date_then_409` | — |
| AC6.3.6 | US6.3 | P0 | TECH-001 | API (pytest) | `test_ac6_3_6_a_successful_send_when_the_audit_trail_is_read_then_it_shows_who_sent` | — |
| AC6.5.1 | US6.5 | P0 | TECH-001 | Unit + API | `test_ac6_5_1_a_sent_offer_expiring_14_june_when_accepted_is_recorded_at_23_59_59_dh` | — |
| AC6.5.2 | US6.5 | P0 | TECH-001 | Unit + API | `test_ac6_5_2_the_same_offer_when_accepted_is_recorded_at_00_00_00_dhaka_time_on_15` | — |
| AC6.5.3 | US6.5 | P0 | TECH-001 | API (pytest) | `test_ac6_5_3_the_same_offer_past_its_cutoff_when_the_offer_list_is_read_without_any` | — |
| AC6.5.4 | US6.5 | P0 | TECH-001 | API (pytest) | `test_ac6_5_4_an_expired_offer_on_a_job_with_1_opening_when_another_applicant_s_offe` | — |
| AC6.5.5 | US6.5 | P0 | TECH-001 | API (pytest) | `test_ac6_5_5_an_accepted_offer_whose_expiry_date_has_passed_when_read_then_it_is_st` | — |
| AC6.6.1 | US6.6 | P0 | DATA-001 | API (pytest) | `test_ac6_6_1_a_job_with_2_openings_1_hired_and_1_sent_offer_when_the_recruiter_send` | — |
| AC6.6.2 | US6.6 | P0 | DATA-001 | API (pytest) | `test_ac6_6_2_that_sent_offer_is_then_declined_when_the_recruiter_sends_the_other_of` | — |
| AC6.6.3 | US6.6 | P0 | DATA-001 | Concurrency | `test_ac6_6_3_a_job_with_1_opening_and_two_draft_offers_when_both_are_sent_at_the_sa` | — |
| AC6.6.4 | US6.6 | P0 | DATA-001 | API (pytest) | `test_ac6_6_4_draft_offers_only_when_openings_are_counted_then_draft_offers_hold_no` | — |
| AC6.6.5 | US6.6 | P0 | DATA-001 | API (pytest) | `test_ac6_6_5_a_job_with_2_openings_1_hired_and_1_sent_offer_when_the_recruiter_edit` | — |
| AC6.6.6 | US6.6 | P0 | DATA-001 | API (pytest) | `test_ac6_6_6_the_same_job_when_the_recruiter_edits_openings_to_3_then_it_is_saved_a` | — |
| AC6.6.7 | US6.6 | P0 | DATA-001 | Concurrency | `test_ac6_6_7_an_offer_being_sent_and_openings_being_lowered_at_the_same_moment_when` | — |
| AC6.7.1 | US6.7 | P0 | DATA-001 | API (pytest) | `test_ac6_7_1_an_applicant_with_a_draft_offer_when_a_second_offer_is_created_then_40` | — |
| AC6.7.2 | US6.7 | P0 | DATA-001 | API (pytest) | `test_ac6_7_2_an_applicant_with_a_sent_offer_when_a_second_offer_is_created_then_409` | — |
| AC6.7.3 | US6.7 | P0 | DATA-001 | API (pytest) | `test_ac6_7_3_an_applicant_with_an_accepted_offer_when_a_second_offer_is_created_the` | — |
| AC6.7.4 | US6.7 | P0 | DATA-001 | API (pytest) | `test_ac6_7_4_an_applicant_whose_only_offer_was_declined_when_a_new_offer_is_created` | — |
| AC6.7.5 | US6.7 | P0 | DATA-001 | Concurrency | `test_ac6_7_5_two_create_requests_for_the_same_applicant_at_the_same_moment_when_pro` | — |
| AC6.7.6 | US6.7 | P0 | DATA-001 | API (pytest) | `test_ac6_7_6_more_offers_on_a_job_than_one_page_when_the_recruiter_lists_offers_the` | — |
| AC6.8.1 | US6.8 | P0 | SEC-001 | API (pytest) | `test_ac6_8_1_an_offer_for_an_applicant_with_a_bangla_name_when_the_letter_page_is_o` | — |
| AC6.8.2 | US6.8 | P0 | SEC-001 | UI (Playwright) | `test_ac6_8_2_the_letter_page_when_printed_then_the_print_layout_shows_only_the_lett` | — |
| AC6.8.3 | US6.8 | P0 | SEC-001 | UI (Playwright) | `test_ac6_8_3_bangla_clause_text_when_printed_then_it_uses_the_bangla_capable_font_a` | — |
| AC6.8.4 | US6.8 | P0 | SEC-001 | API (pytest) | `test_ac6_8_4_the_letter_when_read_then_it_shows_the_salary_in_bdt_the_employment_ty` | — |
| AC6.8.5 | US6.8 | P0 | SEC-001 | API (pytest) | `test_ac6_8_5_a_signed_in_interviewer_when_they_open_the_letter_page_then_403` | — |
| AC6.8.6 | US6.8 | P0 | SEC-001 | UI (Playwright) | `test_ac6_8_6_a_signed_out_visitor_when_they_open_the_letter_page_then_they_are_sent` | — |
| AC6.8.7 | US6.8 | P0 | SEC-001 | UI (Playwright) | `test_ac6_8_7_an_offer_id_that_does_not_exist_when_the_letter_page_is_opened_then_a` | — |
| AC6.8.8 | US6.8 | P0 | SEC-001 | API (pytest) | `test_ac6_8_8_the_letter_page_is_opened_when_it_is_ready_to_print_then_the_whole_let` | — |
| AC6.9.1 | US6.9 | P0 | DATA-001 | API (pytest) | `test_ac6_9_1_an_applicant_at_offer_with_an_accepted_offer_when_moved_to_hired_then` | — |
| AC6.9.2 | US6.9 | P0 | DATA-001 | API (pytest) | `test_ac6_9_2_an_applicant_at_offer_with_only_a_sent_offer_when_moved_to_hired_then` | — |
| AC6.9.3 | US6.9 | P0 | DATA-001 | API (pytest) | `test_ac6_9_3_a_job_with_2_openings_1_hired_and_1_accepted_offer_when_that_applicant` | — |
| AC6.9.4 | US6.9 | P0 | DATA-001 | API (pytest) | `test_ac6_9_4_a_job_with_2_openings_and_1_hired_when_the_second_applicant_is_hired_t` | — |
| AC6.9.5 | US6.9 | P0 | DATA-001 | API (pytest) | `test_ac6_9_5_a_hired_applicant_when_any_move_is_tried_then_409` | — |
| AC6.9.6 | US6.9 | P0 | DATA-001 | API (pytest) | `test_ac6_9_6_a_job_closed_because_it_is_full_when_the_recruiter_tries_to_reopen_it` | — |
| AC6.10.1 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_1_a_job_with_1_opening_and_an_applicant_at_offer_with_a_sent_offer_when` | — |
| AC6.10.2 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_2_that_rejection_when_the_reserved_opening_count_is_read_then_it_is_0_no` | — |
| AC6.10.3 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_3_an_applicant_at_offer_with_an_accepted_offer_when_a_withdrawal_is_reco` | — |
| AC6.10.4 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_4_an_applicant_at_offer_with_a_draft_offer_when_moved_back_to_interview` | — |
| AC6.10.5 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_5_a_rejection_that_withdrew_an_offer_when_the_rejection_is_undone_then_t` | — |
| AC6.10.6 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_6_the_move_and_the_withdrawal_when_either_fails_then_neither_is_saved` | — |
| AC6.10.7 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_7_the_recruiter_withdraws_a_sent_offer_directly_when_done_then_it_is_wit` | — |
| AC6.10.8 | US6.10 | P0 | DATA-001, DATA-004 | API (pytest) | `test_ac6_10_8_the_rejection_in_ac6_10_1_when_another_applicant_s_draft_offer_on_that` | — |
| AC6.1.1 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_1_an_applicant_at_offer_for_a_permanent_job_when_the_recruiter_creates_a` | — |
| AC6.1.2 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_2_a_contract_job_when_an_offer_is_created_then_the_letter_contains_no_pe` | — |
| AC6.1.3 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_3_a_permanent_job_when_an_offer_is_created_then_the_letter_contains_no_c` | — |
| AC6.1.4 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_4_an_applicant_at_interview_when_an_offer_is_created_then_409_the_applic` | — |
| AC6.1.5 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_5_an_offer_was_created_when_a_clause_in_the_catalogue_is_later_edited_th` | — |
| AC6.1.6 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_6_an_interviewer_when_they_try_to_create_an_offer_then_403` | — |
| AC6.1.7 | US6.1 | P2 | BUS-001 | UI (Playwright) | `test_ac6_1_7_an_applicant_s_offers_when_the_offers_panel_is_opened_with_no_offers_t` | — |
| AC6.1.8 | US6.1 | P2 | BUS-001 | API (pytest) | `test_ac6_1_8_an_offer_for_a_permanent_job_when_its_letter_is_built_then_it_contains` | — |
| AC6.1.9 | US6.1 | P2 | BUS-001 | UI (Playwright) | `test_ac6_1_9_an_applicant_at_offer_with_no_offers_when_the_offers_panel_is_opened_t` | — |
| AC6.1.10 | US6.1 | P2 | BUS-001 | UI (Playwright) | `test_ac6_1_10_the_server_answers_500_when_the_offers_panel_loads_when_it_is_shown_th` | — |
| AC6.2.1 | US6.2 | P2 | BUS-001 | API (pytest) | `test_ac6_2_1_an_application_snapshot_of_40_000_60_000_and_a_job_now_at_45_000_65_00` | — |
| AC6.2.2 | US6.2 | P2 | BUS-001 | API (pytest) | `test_ac6_2_2_an_application_snapshot_of_permanent_and_a_job_now_contract_when_the_o` | — |
| AC6.2.3 | US6.2 | P2 | BUS-001 | UI (Playwright) | `test_ac6_2_3_no_difference_when_the_offer_is_created_then_no_warning_is_shown` | — |
| AC6.2.4 | US6.2 | P2 | BUS-001 | UI (Playwright) | `test_ac6_2_4_a_warning_when_the_recruiter_opens_the_send_step_then_the_warning_is_s` | — |
| AC6.2.5 | US6.2 | P2 | BUS-001 | UI (Playwright) | `test_ac6_2_5_a_warning_when_it_is_shown_then_it_is_in_words_and_not_by_colour_alone` | — |
| AC6.4.1 | US6.4 | P2 | — | API (pytest) | `test_ac6_4_1_a_sent_offer_before_its_cutoff_when_the_recruiter_records_accepted_the` | — |
| AC6.4.2 | US6.4 | P2 | — | API (pytest) | `test_ac6_4_2_a_sent_offer_when_the_recruiter_records_declined_then_it_is_declined_a` | — |
| AC6.4.3 | US6.4 | P2 | — | API (pytest) | `test_ac6_4_3_a_draft_offer_when_a_response_is_recorded_then_409` | — |
| AC6.4.4 | US6.4 | P2 | — | API (pytest) | `test_ac6_4_4_an_accepted_or_declined_offer_when_another_response_is_recorded_then_4` | — |
| AC6.4.5 | US6.4 | P2 | — | API (pytest) | `test_ac6_4_5_an_unknown_response_value_when_sent_then_422_naming_the_field` | — |
| AC6.4.6 | US6.4 | P2 | — | API (pytest) | `test_ac6_4_6_a_recorded_response_when_the_audit_trail_is_read_then_it_shows_who_rec` | — |

## Deferred Criteria Closure

| Criterion | Test written when | Closes in checkpoint |
|---|---|---|
| AC1.1.1 | US2.1 is built | QC2 |
| AC1.1.2 | US6.1 is built | QC6 |
| AC1.4.7 | US2.3 is built | QC2 |
| AC1.5.1 | US2.1 is built | QC2 |
| AC2.3.5 | US6.9 is built | QC6 |
| AC2.4.5 | US4.2 is built | QC4 |
| AC2.5.3 | US6.9 is built | QC6 |
| AC3.2.2 | US4.4 is built | QC4 |
| AC3.2.3 | US4.5 is built | QC4 |
| AC4.3.6 | US5.1 is built | QC5 |
| AC4.4.2 | US5.6 is built | QC5 |
| AC4.6.5 | US5.6 is built | QC5 |
| AC4.6.6 | US6.9 is built | QC6 |

A checkpoint whose own deferred criteria are still open passes with them listed as carried; the later checkpoint named here must close them before it can pass.

## Gate Decisions

| Checkpoint | Status now | Becomes PASS when |
|---|---|---|
| QC1 | CONCERNS (tests not yet written) | Every criterion in QC1 passes and its carried criteria are closed |
| QC2 | CONCERNS (tests not yet written) | Every criterion in QC2 passes and its carried criteria are closed |
| QC3 | CONCERNS (tests not yet written) | Every criterion in QC3 passes and its carried criteria are closed |
| QC4 | CONCERNS (tests not yet written) | Every criterion in QC4 passes and its carried criteria are closed |
| QC5 | CONCERNS (tests not yet written) | Every criterion in QC5 passes and its carried criteria are closed |
| QC6 | CONCERNS (tests not yet written) | Every criterion in QC6 passes and its carried criteria are closed |

Decisions are advisory (BMAD QA); the person sets the final quality bar.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-15 | 0.1 | Test design for all 39 stories and 289 criteria, prioritised by the risk profile; deferred criteria mapped to closing checkpoints | Quinn (QA) |
| 2026-12-15 | 1.0 | AC3.1.5 corrected to a UI test; SRS testing requirements (incl. Vitest) restated; approved by the person | Quinn (QA) |
| 2026-12-15 | 1.1 | Units Generation review: AC1.1.1, AC1.1.2, AC1.4.7 and AC1.5.1 deferred with interim tests, synchronised with the user stories; no criterion, priority or level changed | Quinn (QA) |
