## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17T00:00:00Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/nfr-design/scalability-design.md > NFR7.7 and logical-components.md > applications.services | The design calls `core.locking.locked(job_id)` and says it does the `SELECT ... FOR UPDATE` on the job. The real `locked()` in app/core/locking.py takes no argument and locks nothing. It only opens the atomic block and sets `lock_timeout`. U2 takes the row lock itself with `Job.objects.select_for_update().get(pk=job_id)` in jobs/services.py. A developer who follows the text calls a signature that does not exist, or skips the lock and loses the apply-versus-close guarantee. | Rewrite NFR7.7 and the services row as `with locked():` followed by the job row lock, reusing U2's locked-job getter from jobs/services.py. Name the getter. | New |
| R-02 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/nfr-design/security-design.md > NFR5.13 and NFR5.16 | Three parts of the multipart path are not pinned down. (a) app/config/settings.py sets `DEFAULT_PARSER_CLASSES` to `JSONParser` only, so the API view must declare `parser_classes = [MultiPartParser]`. Without it the multipart POST gets 415. (b) The body-size middleware must be listed before `CsrfViewMiddleware` in `MIDDLEWARE`. That middleware reads `request.POST` for the form token, which parses the whole multipart body, and a guard placed after it checks nothing. (c) The guard's 422 is described as a plain error answer. On the no-JavaScript page form `/jobs/{id}/apply` it would show raw JSON instead of the job page with the message beside `cv`, which contradicts NFR11.4. The CSRF check itself (`CsrfChecked` on an anonymous request) works, because anonymous requests skip authentication-time CSRF and the permission runs it explicitly. | State the three points: `parser_classes = [MultiPartParser]` on the API view, the middleware position before `CsrfViewMiddleware`, and that on the page address the guard either re-renders the job page with the 422 or lets the page view handle the oversize case. Add a test that posts an oversized body to each address. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/nfr-design/scalability-design.md > NFR7.8 | `Conflict("duplicate_application")` would produce code `conflict`. `Conflict` takes a message, not a code, so `duplicate_application` would become the message text. app/core/errors.py already maps the `one_application_per_person` IntegrityError to 409 `duplicate_application` in `CONSTRAINT_CONFLICTS`, but only the DRF handler uses that map. The page view needs its own mapping. | Let the IntegrityError reach `to_problem` instead of raising `Conflict`, and have the page view use `to_problem` too. The savepoint stays harmless but is not needed to keep the transaction usable. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/nfr-design/reliability-design.md > NFR12.8 | The try/except is described as inside the locked transaction, yet it is also said to cover the 409 `try_again` that `locked()` raises. `locked()` converts a lock failure in its `except` after the body has been left, so a handler inside the body never sees that error. A failure when the transaction commits would also leave the file behind. The delete itself can raise and hide the original error. | Put the try/except around the whole `with locked():` block. Delete with a guarded call that logs and swallows its own error before re-raising the original. Add a test that makes `locked()` raise `TryAgain` after the save and checks the folder is empty. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/nfr-design/security-design.md > NFR5.16 and NFR5.19 | A request with no or a false `Content-Length` (chunked) is stopped only after Django has streamed the whole body to a temporary file. `DATA_UPLOAD_MAX_MEMORY_SIZE` does not cover files. The zip check sums declared `file_size` values, which holds because Python's `zipfile` reads no more than the declared size per member, but pypdf has no equivalent bound. | Record the residual risk as accepted for a local-only system. Optionally add a check on the temporary file's size before running `detect_cv_type`. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/nfr-design/performance-design.md > NFR9.4 | The CV is copied to storage while the job row lock is held. A slow disk holds up close and reopen for the same job until their 5 s lock timeout. | Note the choice. Or save the file before taking the lock and delete it on any failure, which the same cleanup already covers. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| traceability sensor | PASS (as stated in the dispatch) | Not re-run. |
| Reuse check against app/core and app/config | `locked()` takes no arguments; `DEFAULT_PARSER_CLASSES` is JSON only; `CsrfViewMiddleware` is global; `CONSTRAINT_CONFLICTS` already holds `one_application_per_person` | These facts back the first two Major findings and the first two Minor findings. |

### Summary

The design can be implemented with the stated tools. Two reuse and wiring claims (the `locked` signature, and the multipart parser and middleware order) must be corrected before coding, and the failure-path cleanup should wrap the whole locked block. None of these is a Critical defect.
