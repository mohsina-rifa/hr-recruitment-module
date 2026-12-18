## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/security-design.md > NFR4.1 and NFR14.1 rows; app/jobs/serializers.py | The design says text is stored as entered (NFC) and compared after Unicode NFC normalisation. No code in app/ normalises or compares text with NFC. U1 compares no free text (email is only lower-cased), so nothing breaks now, but the design promise is unmet and untraced. | Either add NFC normalisation for job text input, or record in traceability.json that NFC comparison moves to the Unit that first compares text (search or duplicate checks), with its owner. | Resolved (reviewer) |
| R-02 | Minor | app/jobs/rules.py > job_is_open; app/jobs/selectors.py > public_jobs | Both are defined but nothing in production code calls them. Only tests call them. The team rule says no dead code. They are prepared for U2, and the docstring says so. | Keep them if the plan names them as U1 deliverables for U2. Otherwise move them to U2 when it uses them. | Resolved (reviewer) |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/code-generation/traceability.json > AC1.1.1 | AC1.1.1 (start with one command and see the job list) has no test named after it. The entry points at the health test `test_ac1_1_6_...` plus a manual release check done on 2026-12-15. The ACs are declared interim, but the team rule asks for an AC-named test. | Add a test or e2e check named after AC1.1.1 (for example, that the compose file and health endpoint exist), or record the manual check as the accepted evidence at the gate. | Resolved (reviewer) |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/code-generation/code-summary.md > Departures | AC1.1.4 and AC1.1.8 tests were written after the code, which is a departure from the team's acceptance-test-first ordering. It is declared. The two tests are file and README checks and carry little risk. | No change needed. The person can accept the departure at the gate. | Resolved (reviewer) |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/code-generation/code-generation-plan.md > steps 15 and 21 | The approved step text still lists `job_is_open` as a U1 deliverable. Only the "Reconciliation after approval" section (line 155) says it moved to U2. A reader of the steps alone is misled. | Add a short "moved to U2" note to steps 15 and 21, or leave as is, since the reconciliation section is explicit. | New |

> R-01 Reviewer note: `normalise_staff_email` in app/accounts/models.py applies NFC, then trim, then lower-case. The manager and seed.py both use it. app/accounts/tests/unit/test_email.py checks that decomposed and composed forms match. Free-text search NFC is carried to U2 in unit-of-work.md.

> R-02 Reviewer note: `job_is_open` and its tests are removed (no matches in app/). It is carried to U2 in unit-of-work.md. `public_jobs` stays for the approved interim tests of AC1.4.7 and AC1.5.1, which code-summary.md records.

> R-03 Reviewer note: `test_ac1_1_1_interim_migrations_are_applied_and_health_answers_on_start` exists in app/core/tests/test_us1_1_start.py and traceability.json AC1.1.1 points to it.

> R-04 Reviewer note: code-summary.md and memory.md now record the test-first deviation for AC1.1.1, AC1.1.4 and AC1.1.8. Nothing is hidden.

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| make test-api (pytest) | 167 passed, 98.84% line coverage, floor 80% | I re-ran it. It matches the developer's report. |
| make lint, Vitest, Playwright | Not re-run | The developer reports them clean. I took these on trust. |
| .gitignore check | `__pycache__/` is present (line 83) | The requested change is done. |

### Summary

All four prior Minor findings are resolved, and the records (plan reconciliation, code-summary, traceability, unit-of-work carry-over) agree with the code. Only one cosmetic Minor remains.
