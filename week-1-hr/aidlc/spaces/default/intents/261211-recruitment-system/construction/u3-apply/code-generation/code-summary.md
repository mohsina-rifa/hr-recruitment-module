# Code Summary — u3-apply

BMAD agent: Dev (James)

## What was built

All 27 plan steps are done. The full file list is in `source-manifest.json` (59 files). Every U3 acceptance criterion, business rule and detailed NFR, mapped to its tests, is in `traceability.json`; the traceability check passes on it (no gaps, no orphans).

- **Data (`applications/models.py`, migration `0001_initial`):** `Application` with the job, full name, email as typed, `email_key`, the generated `cv_file` name (unique), `cv_original_name`, `cv_type`, `cv_size`, the salary and type snapshot, `step` (default `applied`), `rejected_from` (empty until U4), `version` (1) and `created_at`. Constraints: `one_application_per_person` (unique job and `email_key`, at every step) and `application_snapshot_salary_order`. Index `application_job_created` on (job, created_at) for U4's list.
- **Rules (`applications/rules.py`):** `normalise_email` calls the staff rule `normalise_staff_email` (NFC, trim, lower), so both use one implementation. `valid_email` checks 1 to 254 characters after trimming and exactly one `@` with text on both sides. `clean_full_name` NFC-normalises and trims, then allows 1 to 150 characters. The form's messages live here too.
- **CV check and storage (`applications/cv.py`):** `detect_cv_type` refuses an empty file, then anything over 5 × 1024 × 1024 bytes. It then tries pypdf (no password needed, at least one page) and then python-docx, after a zip check (at most 1,000 members and 50 MB expanded). Any reader error means 422 `cv`. The browser's name and content type are never read. `clean_filename` keeps only the last path part and drops control and bidirectional characters. It cuts the result to 150 characters and falls back to `cv.<type>`. `cv_storage()` is a `FileSystemStorage` under `PRIVATE_MEDIA_ROOT/cvs` with `0o600` files. Files are saved as `uuid4().hex` plus the type. `delete_cv` ignores a missing file and logs a failed delete without raising it.
- **Service (`applications/services.py`):** `ApplyService.apply(job_id, full_name, email, cv, now)` runs in this order: job lookup (404 for a draft or unknown job), then `ApplySerializer` with every bad field in one 422, then the CV is saved. After that, `with locked():` takes the job row lock through the new `jobs.selectors.lock_job` and checks `job_is_open(job, now, hired_count(job_id))`. A closed job gets 409 `conflict` with "This job is no longer taking applications." The insert runs in a savepoint. The `IntegrityError` reaches `core.errors`, which already maps `one_application_per_person` to 409 `duplicate_application`. A `try/except BaseException` wraps the whole locked block, deletes the CV and re-raises. Each apply logs one `application.apply` line with the job id, the application id when one was created, and the result code.
- **API (`applications/api.py`):** `POST /api/v1/public/jobs/{id}/applications` is anonymous, with `CsrfChecked` and `parser_classes = [MultiPartParser]`. It answers 201 with `id`, `step` and `created_at`, or the shared error body. A failed CSRF check is logged as `csrf_failed`.
- **Body-size guard (`applications/middleware.py`):** listed before `CsrfViewMiddleware`. It checks for a POST with a `Content-Length` over 5 MiB + 64 KiB to one of the two apply addresses. On the API address it answers at once with 422 naming `cv`. On the page address it marks the request, and the page view answers 422 with the job page and the size message beside the CV field.
- **No-JavaScript page (`applications/views.py`, `templates/applications/`):** `POST /jobs/{id}/apply` calls the same service. A success redirects (303) to the job page and sets a session key, so the confirmation shows in place of the form once. A refusal shows the job page again with the refusal's status (422 or 409). The page keeps the typed name and email and puts each message beside its field. An error summary links to each field, and `autofocus` goes to the first field in error. The job page (`jobs/views.py`) now builds its context through `job_page_context`, and gets the apply area from `applications.views.apply_context` (imported inside the view, as Jobs already does for `applications.selectors`).
- **Browser script (`static/js/apply-form.js`, Alpine CSP):** checks the CV's extension and size before sending (nothing is sent on failure). While sending, the button shows "Sending…" and is disabled, and the form goes to the API with `X-CSRFToken` through the existing `api.js` client, which now sends a `FormData` body as it is. On a refusal the typed answers stay in the form, each message goes beside its field (a duplicate uses the form's own wording), and focus moves to the first field in error or to the summary. After a 201 the confirmation replaces the form.
- **Seed (`applications/seed.py`):** runs after the jobs seed in the seed command. When no application exists, it applies as three invented people (one with a Bangla name) to the open seeded jobs "Backend Developer (Python)" and "Customer Support Lead", through `ApplyService`, using two committed seed CVs (`seed_cvs/invented-cv.pdf`, `invented-cv.docx`). If any application exists, it does nothing.
- **Other:** `pypdf` 7.4.0 and `python-docx` 1.2.0 were added to `pyproject.toml` and locked with hashes by `make lock`. `openapi.yaml` was regenerated with the apply endpoint. The README now describes the apply form and where CVs are kept, and says that `docker compose down -v` removes CVs together with the database.

## Results (run on 2026-12-17)

| Check | Result |
|---|---|
| `make lint` | Exit 0. Ruff check: all checks passed (C901 limit 15). Ruff format: 116 files already formatted. djLint: 17 files, 0 errors, 0 files would change. ESLint: 0 problems. jscpd: 0 clones (0.00%) in 113 files. |
| `make audit` | Exit 0. pip-audit: no known vulnerabilities (includes pypdf 7.4.0, python-docx 1.2.0, lxml 6.2.1). npm audit for web and e2e: 0 vulnerabilities. |
| `makemigrations --check --dry-run` | Passes inside pytest (`test_every_model_change_has_a_committed_migration`) |
| pytest (`make test-api`) | 441 passed. Line coverage 99.37% (1422 statements, 9 missed; floor 80%). Every `applications` module is at 93% or higher. |
| Vitest (`make test-web`) | 56 passed in 4 files. Lines 94.17%, statements 91.62%, branches 94.11%, functions 84.5% (floor 65% lines). |
| Playwright (`make test-e2e`) | 36 passed (18 tests, each on a desktop and a phone screen) |
| `make test` | Exit 0, all three parts green in one run |

Not run: the Docker image check (`docker compose build app`, `docker compose up`), so installing the two new packages inside the image has not been tried. The tests ran against the PostgreSQL 17 container and the app that Playwright starts.

## Test-first evidence

- The four AC-named pytest files for US3.1–US3.4 (plan steps 3–6) were written and run before any U3 code. On the first run, 56 failed and 1 passed. Two page tests lacked the `db` fixture, so they failed on set-up rather than on behaviour. After that set-up fix the count was **55 failed, 2 passed** out of 57. The two that passed did so only because nothing existed yet: `test_a_closed_jobs_page_has_no_apply_form` (no page had a form) and `test_a_draft_or_unknown_job_answers_the_404_page` (the route did not exist).
- The Playwright spec `e2e/tests/apply.spec.ts` (step 7) was run before the code: **12 failed** (6 tests on two screens).
- After steps 8–18, all 57 scenarios and all 12 browser runs passed.
- Written after their code, as the team's custom posture says: the rule and CV unit tests (`unit/test_rules.py`, `unit/test_cv.py`), `test_apply_service.py`, `test_concurrency.py`, `test_seed.py` and `web/tests/apply-form.test.js`. These include the FormData test for `api.js` and `test_nfr6_5_pdf_reader_warnings_that_quote_the_file_are_not_logged`, which was written after the logging setting it checks.

## Interim and handed-off criteria

| ID | Here | Final test |
|---|---|---|
| AC3.2.2 | `test_ac3_2_2_interim_rejected_applicant_cannot_apply_again_by_constraint` (step set in the database) | named test in u4-pipeline-screen |
| AC3.2.3 | `test_ac3_2_3_interim_withdrawn_applicant_cannot_apply_again_by_constraint` (step set in the database) | named test in u4-pipeline-screen |
| AC3.1.4 | the saved Bangla name, and the name shown back (escaped) on the form | "shown to the recruiter" checked again in u4-pipeline-screen |
| BR1.1 (full job) | `test_br1_1_interim_a_full_job_answers_409_conflict_with_injected_hired_count` | real hired count in u4-pipeline-screen |
| AC2.4.1, AC2.4.2 (carried from U2) | `test_ac2_4_1_accepts_an_application_at_17_59_59_utc_on_the_deadline_date`, `test_ac2_4_2_refuses_an_application_at_18_00_00_utc_on_the_deadline_date` | done here |

## Departures from the plan

- **Templates folder:** the three apply templates are in `app/templates/applications/` instead of `app/applications/templates/`, because `make lint` runs djLint on `app/templates` only.
- **Files changed outside the Touches list:**
  - `jobs/services.py` now calls `jobs.selectors.lock_job`, and its private `_lock_job` was removed, so only one copy of the row-lock getter exists.
  - `static/js/api.js` sends a `FormData` body without a JSON Content-Type. `static/js/main.js` registers `applyForm` and reads both JSON blocks through one `readJson` helper.
  - `static/css/app.css` gained the success notice and the summary list.
  - `app/conftest.py` gained the autouse `cv_dir` fixture for the whole suite, because the seed tests in `core` and `jobs` now also write CVs.
  - `core/tests/support.py` gained `job_row_locked`, and U2's `jobs/tests/test_concurrency.py` now uses it. This removed a jscpd clone with the new lock-timeout test; the test checks the same thing as before.
  - `e2e/scripts/start-app.sh` points `PRIVATE_MEDIA_ROOT` at a fresh `build/e2e-private`, so browser runs never write into `build/private`.
  - `config/settings.py` sets the `pypdf` logger to ERROR. pypdf's warnings about malformed uploads quote bytes from the file, and the refusal is already logged as `application.apply`.
- **`rejected_from`** is an empty string until U4 rather than NULL. Ruff's DJ001 refuses `null=True` on a text field, and no rule is switched off.
- **`email_key`** allows 512 characters, because lower-casing can lengthen a few characters beyond the 254 allowed for the typed address.
- **CSRF on the page address (please review):** `apply_page` is marked `csrf_exempt`, and its inner `_apply_checked` is wrapped in `csrf_protect`. The CSRF check therefore still runs on every request that is read, but only after the size check, so an oversize body is refused without being parsed (NFR5.16). An oversize request writes nothing. A test (`test_the_page_form_without_a_csrf_token_answers_403_and_saves_nothing`) shows that the page form without a token still gets 403.
- **CSRF failures on the page address** are answered by U1's `csrf_failure` view (403 JSON body), as before, and are not logged as `application.apply`. Only the API address logs `csrf_failed`.
- **Confirmation once:** after a no-JavaScript success, the anonymous session holds the job id until the next view of the job page, which removes it. Plain visits never create a session.
- **Test changed after the code:** `test_ac3_4_6_success_answers_303_and_the_job_page_shows_the_confirmation_once` first checked that the confirmation text was absent after a reload. The form page keeps a hidden copy of that text for the script to show after a 201, so the test now checks that no visible (not `hidden`) confirmation element is present. The behaviour it checks is unchanged.
- **One extra test beyond the plan:** `test_nfr7_9_an_apply_waiting_more_than_5_seconds_for_the_job_lock_is_try_again` holds the job row lock for real, adding about 5 s to the suite.
- **Fixtures:** the binary CV fixtures were generated with pypdf, python-docx and zipfile. The one-off generator script was kept under git-ignored `build/scratch/`, run once, then deleted, because the plan names no generator. `zipbomb.docx` is a real Word document plus a member that expands to 51 MiB, so only the expanded-size limit refuses it. The two seed CVs are copies of `real.pdf` and `real.docx`.
- **Context7 unavailable** (invalid API key). The pypdf 7.4 behaviour was checked in the installed sources and against the fixtures. Alpine's CSP build expression support was checked in the vendored file.
- **Process slips:**
  - One package-install command had a `git diff --stat` appended by mistake. The permission system blocked that command and it never ran; it was re-run without the git part. No other git command was attempted.
  - The `make test` output was sent to a log file under `build/scratch/` to read the results, then deleted.
  - One no-op shell heredoc (`cat >> /dev/null`) was run by mistake. It wrote nothing.

## Follow-up after U3 approval (2026-12-17)

Requested by the person after approval; no new scope.

- **Upload without a usable size header:** `test_an_upload_without_a_usable_size_header_is_refused_with_422_cv_and_stores_nothing` (in `test_us3_3_cv.py`) sends an over-limit CV with an empty and with a non-numeric `Content-Length`. The body guard cannot measure such a request, so the CV size check after parsing refuses it: 422 naming `cv`, no file stored, no row saved. The test passed against the existing code.
- **Docker rebuild found a bug:** the image runs Python 3.13, which evaluates annotations when a class is built. In `ApplySerializer.validate_cv`, the return annotation `cv.CheckedCv` resolved `cv` to the serializer's own `cv` file field instead of the `applications.cv` module, so the app could not start in Docker. Local tests run on Python 3.14, which evaluates annotations lazily, so they passed. Fix: `serializers.py` imports `CheckedCv` and `detect_cv_type` by name. Regression test: `unit/test_serializer_annotations.py` evaluates the annotations as 3.13 does; the old pattern fails it.
- **Docker check after the fix:** `docker compose build` succeeded with pypdf 7.4.0 and python-docx 1.2.0 installed from the hashed lock file. `docker compose up -d` started both services healthy. Against the running container: an apply without a CSRF token answered 403; with a token, 201; the same email in another case, 409 `duplicate_application`; the stored CVs in `/data/private/cvs` have mode 0600 and random names; `/static/`, `/media/cvs/` and `/cvs/` addresses for a stored CV answer 404. The stack was stopped afterwards. This check left one test application (`docker.check@example.com`) in the Docker database volume.
- **CSRF confirmed:** `test_ac3_1_9_an_apply_without_a_csrf_token_answers_403_and_saves_nothing` (API), `test_the_page_form_without_a_csrf_token_answers_403_and_saves_nothing` (page form) and `test_nfr6_6_a_refused_csrf_check_is_logged_as_csrf_failed` all pass, and the live container answered 403 without a token.
- **Results:** `make lint` exit 0 (0 clones), `make audit` exit 0, `make test` exit 0: pytest 444 passed at 99%, Vitest 56 passed at 94.17% lines, Playwright 36 passed.
