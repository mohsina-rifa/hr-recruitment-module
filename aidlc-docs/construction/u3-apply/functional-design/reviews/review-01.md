## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17T00:00:00Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/functional-design/rules.md > BR3.3 and functional-spec.md > W1 step 6 | The file is written after the job lock is taken and before the insert, so a duplicate wastes a write inside the lock. "Register its deletion if the transaction does not commit" names no mechanism. A duplicate raises IntegrityError inside the transaction, so the insert needs a savepoint. A crash between the write and the commit leaves an orphan file. | Say that the insert runs in a savepoint (or the file is written after the insert), that deletion runs on rollback and on any exception, and that a crash orphan is accepted or swept. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/functional-design/functional-spec.md > W2 | The no-JavaScript post gives no HTTP status for the re-rendered page on 422, 409, 403 or 404. It also does not say whether the page is rendered by U2's job-page view or by a U3 view at the same address. | Add one line: the status codes the page returns on each refusal, and which view owns the apply address. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/functional-design/rules.md > BR4.1 and BR4.3 | There is no cap on request body size before the 5 MB check, so an oversized upload is read in full. The CV storage location setting (env var, Docker volume) is not named. pypdf runs on untrusted input with no stated safe-failure rule. | Note a request size limit (for example Django upload settings), an env-configured private storage path that is persistent and outside the web root, and that any reader exception means 422 `cv`. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/functional-design/entities.md > Application | Attribute names differ from components.md (`cv_kind` vs `cv_type`, `*_snapshot` vs `snapshot_*`). `rejected_from` is absent; U4 presumably adds it. `cv_original_name` is required, but a name that cleans to empty has no rule. | State that U4 adds `rejected_from`, fix the field names, and give a fallback name for an empty cleaned name. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/functional-design/rules.md > BR3.1 and BR2.1 | The email helper is "shared with staff emails", but C6 lists `normalise_email` under Applications rules. Ownership is unclear, and C6 does not mention NFC. | Name the single owner and location of the helper. Apply the NFC full-name normalisation and the email key from the same implementation. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u3-apply/functional-design/traceability.json > AC3.1.4 | AC3.1.4 says the Bangla name is "shown to the recruiter", which needs the U4 screen. U3 maps it only to BR2.1. | Record that U3 tests the stored name unchanged and that the display half is covered in U4. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| traceability sensor | PASS (per brief, not re-run) | All AC3.1.x to AC3.4.x are mapped. |

### Summary

Nothing in the design would break implementation. The check order (CSRF, then job lookup, then fields, then lock, then open check, then file and insert) is consistent with C1, C6 and C9, and the lock order is job then application. Every AC maps to a rule, and the no-file-left-behind design works. The findings are all Minor clarifications: the cleanup mechanism, the no-JavaScript status codes, upload limits and storage settings, field names against components.md, and the AC3.1.4 display half.
