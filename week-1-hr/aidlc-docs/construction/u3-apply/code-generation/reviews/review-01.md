## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | app/applications/views.py > apply_page (csrf_exempt) and app/applications/middleware.py > ApplyBodyLimitMiddleware | The oversize page path returns the 422 job page before any CSRF check. This is harmless: it writes nothing and the CSRF check stays on the only path that writes (_apply_checked with csrf_protect, proven by test_the_page_form_without_a_csrf_token_answers_403_and_saves_nothing). It also means an oversize body sent without a token gets 422, not 403. The same holds for the API path. | Optional: add a one-line test that an oversize body without a token writes nothing, and record the 422-before-403 order in the design notes. | New |
| R-02 | Minor | app/applications/middleware.py > _content_length | The guard trusts Content-Length. A chunked body without it reaches the parser; the CV size check then refuses it after parsing, as the module docstring says. Nothing in the tests covers a missing Content-Length. | Optional: add a test for a body with no Content-Length that holds a CV over 5 MiB (expect 422 cv), or record the reliance on the web server's own body cap. | New |
| R-03 | Minor | app/applications/cv.py > zip_within_limits | The member and size limits use the declared file_size from the zip headers. Python's zipfile caps each read at that declared size, so a forged header cannot expand an entry further. Only the zip central directory is trusted, which is acceptable. | No change needed. Add a comment saying why declared sizes are safe. | New |
| R-04 | Minor | app/applications/services.py > _apply (except BaseException) | The cleanup catches BaseException, so it also runs on KeyboardInterrupt or SystemExit. This is correct for removing the file, and it re-raises. | None. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| make lint | Ran; the tail shows 0 clones (duplication 0%) and no error in the visible output | Lint and duplication are clean on the visible output. I did not run `make test` (it needs the database and a browser). The suite result rests on the code-summary claim. |
| Design traceability (traceability.json) | Every AC3.1.x to AC3.4.x, AC2.4.x, BR and NFR has a named test, and the named tests exist in the files I read | AC coverage verified by name for test_us3_1 and test_us3_2. The rest was spot-checked, not run. |

### Summary

I checked the design points against the code. Duplicate prevention uses the `one_application_per_person` constraint, with the savepoint-wrapped insert mapped to 409 duplicate_application via `CONSTRAINT_CONFLICTS`, and `normalise_email` is NFC, trim, lower. CV type is judged by content (PDF decrypt and at least 1 page, DOCX zip limits of 1000 members and 50 MiB, 5 MiB limit, body limit 5 MiB + 64 KiB). Storage is private under `PRIVATE_MEDIA_ROOT/cvs` with no route. The CV is saved before the lock and deleted on any failure of the locked block, including TryAgain. Lock order is job then application, with a 5 s lock timeout mapped to try_again. The cutoff is `job_is_open` against the 18:00 UTC deadline cutoff. The csrf_exempt page deviation is sound: CSRF is enforced on the write path and a test proves 403. I found no Critical or Major issues.
