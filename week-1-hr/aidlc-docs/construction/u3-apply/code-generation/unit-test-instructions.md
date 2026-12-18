# Unit Test Instructions — u3-apply

BMAD agent: Dev (James)

## Prerequisites

`make install` done, and the database running (`make db`, PostgreSQL on 127.0.0.1:55432). The runners are U1's: pytest with pytest-django, Vitest in `web/`, Playwright in `e2e/` (its config starts the app). Tests write CVs to a temporary `PRIVATE_MEDIA_ROOT` per test, never to `build/private`.

## Unit-scoped commands (run from the workspace root)

```
# U3 API, page, service, concurrency and seed tests
python -m pytest app/applications/tests --cov=app/applications --cov-report=term-missing

# Rule and CV-check unit tests only (no database, no network)
python -m pytest app/applications/tests/unit --no-cov

# Apply-level deadline tests carried from U2
python -m pytest app/applications/tests/test_us3_1_apply.py -k "ac2_4" --no-cov

# Browser JS (apply form)
npm --prefix web run test -- tests/apply-form.test.js

# Browser flows for apply (Playwright starts the app itself)
npm --prefix e2e run test -- tests/apply.spec.ts
```

## Coverage floors

API at least 80% line coverage and web at least 65% line coverage, for the whole project; Build and Test checks them on the full suite with `make test`. A Unit-scoped run above does not judge those floors.

## Mocking and test data

- Time: pass `now` explicitly to `ApplyService.apply`; the deadline tests use 17:59:59 and 18:00:00 UTC on the deadline date.
- Opening counts: `hired_count` is still 0 (U4 replaces it); a full job is tested by patching `applications.selectors.hired_count` to return the openings.
- CVs: committed fixtures in `app/applications/tests/fixtures/`; the 5 MB and 5 MB + 1 PDFs are built in the test from `real.pdf` padded with a trailing comment.
- Jobs come from `app/jobs/tests/factories.py`; applicants are invented, with Bangla and English names.
- Concurrency tests use real threads against the real database (`transaction=True` tests), not mocks.

## Naming

Each acceptance criterion and edge case has a test named after it, for example `test_ac3_3_7_refuses_a_pdf_of_5_mib_plus_one_byte`.
