## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-requirements/tech-stack-decisions.md > NFR11.1 | NFR11.1 states the usability targets (360 px wide, keyboard use, real labels) but has no check named for U1; the table's last column is "Why" and only points at "NFR11". NFR11 also asks for loading, empty and error states, and for status never shown by colour alone; neither appears. | Add a "Verified by" entry for NFR11.1 (for example a Playwright check at 360 px) and add the error-state and no-colour-alone targets, or record that U1's only screen is the sign-in page and say what is checked there. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-requirements/scalability-requirements.md > NFR7.1, NFR7.2 | The concurrency targets for publish, openings edits and `try_again` are checked only by "Concurrency test" or "Simultaneous publish or edit stays correct". No AC or named test ID is given, unlike the other rows. | Name the test, or state that no U1 acceptance criterion covers it and that the test is added in Code Generation. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-requirements/security-requirements.md > NFR5 sub-IDs | NFR5 is marked OK but the sub-IDs omit two NFR5 parts: private CV storage with generated names, and per-object authorisation on every read and write. The CV storage part is not a U1 concern, but the file never says so. | Add one line saying CV storage belongs to the applying Unit and that per-object checks in U1 are NFR5.5. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-requirements/observability-requirements.md > NFR1.3 | NFR1.3 repeats NFR1.2 (shared error body) and sits outside the NFR1 file group. The audit-event requirement for U1 (audit details hold field changes only) lives in NFR6.1 in a different file. | Optionally merge NFR1.3 into NFR1.2 or note the overlap. Not blocking. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-requirements/security-requirements.md > NFR5.6 | The requirement says "same 401 message for a wrong password and an unknown email". The updated sign-in rule normalises the email (NFC, trim, lower-case) before lookup, and the requirement does not mention this. It is not a contradiction, but the uniform-401 check should also cover a differently cased or padded email. | Optionally add a note to NFR5.6 that the uniform 401 applies after normalisation. | New |

> R-01 Not re-checked this round

> R-02 Not re-checked this round

> R-03 Not re-checked this round

> R-04 Not re-checked this round

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual grep of NFR files for email normalisation, `public_jobs` and `job_is_open` | No stale references. The NFR files do not mention `job_is_open`, and NFR6.1 only says that logs hold no emails. | The upstream changes (email normalisation, `job_is_open` moved to U2, `public_jobs` in U1 returning published jobs with deadline today or later) do not conflict with any NFR. |

### Summary

The NFR set is still consistent with the updated functional design. No NFR depends on the moved `job_is_open` rule, and the email normalisation only needs an optional wording note in NFR5.6.
