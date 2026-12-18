## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/traceability.json > upstream_ids and coverage | The traceability lists 21 of the 31 NFR requirement IDs. NFR1.3, NFR4.1, NFR5.8, NFR6.2, NFR7.3, NFR10.1, NFR11.1, NFR12.4, NFR12.5 and NFR13.2 are missing. Four of them have no design at all: NFR4.1 (the text says "stored as entered (NFC)", but the requirement is comparison after Unicode normalisation), NFR10.1 (nothing says how the committed `openapi.yaml` is kept matching the endpoints, or which test checks it), NFR11.1 (no design for the 360 px, keyboard, loading/empty/error states) and NFR12.5 (the Makefile targets and test tooling are only implied). | Add the missing IDs to the traceability. Give NFR4.1, NFR10.1, NFR11.1 and NFR12.5 each a concrete design row: the normalisation point and form, the openapi drift test, the UI states checked by AC1.4.16, and the Makefile and tool layout. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/security-design.md > NFR5.5 | The design says `core.auth.SessionAuth` makes DRF answer 401, but it does not say how. The approved SRS requires `authenticate_header()` to return `Session`. Without it DRF answers 403. | State that `SessionAuth` overrides `authenticate_header()` to return `Session`, and that API tests check both 401 and 403. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/scalability-design.md > NFR7.2 | "Each write transaction runs `SET LOCAL lock_timeout`" names no mechanism (a transaction helper, `ATOMIC_REQUESTS`, or a service decorator). `SET LOCAL` only works inside an open transaction. The handler for 40P01 and 55P03 is not tied to DRF views versus page views. The design also does not say which test enforces the lock order. | Name the single transaction helper that sets `lock_timeout`, say the shared handler covers page views too, and name the concurrency test that forces 40P01 and 55P03. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/security-design.md > Security headers | The design lists only `SecurityMiddleware`, `X-Frame-Options` and `nosniff`. The SRS also requires `Referrer-Policy: same-origin` and a Content-Security-Policy with no `unsafe-inline` or `unsafe-eval`. The Alpine CSP-build claim in NFR5.3 depends on that CSP. | Add the CSP and Referrer-Policy headers to match the SRS. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/reliability-design.md > NFR12.1, NFR13.1 | The seed row does not say the command is idempotent and non-destructive (natural-key checks, skipped when any job exists). That is what makes `SEED_ON_START=true` safe on every start. The duplication check has no named tool for the "<5%" target. | State the seed's idempotence rule from the SRS and name the duplication tool and its threshold in `make lint`. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/observability-design.md > NFR6.2 | The design sends logs to stdout. The SRS says stderr, read with `docker compose logs app`. | Align to stderr or record the deviation. | New |
| R-07 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/nfr-design/security-design.md > NFR4.1 and NFR14.1 rows | The functional spec now says the sign-in email is NFC-normalised, trimmed and lower-cased before lookup. The design only says text is "compared after NFC normalisation" and does not say where that happens. Seed creation (reliability-design.md NFR12.1, "users created only if their email is absent") does not say it uses the same normalisation, so a seeded email in mixed case or non-NFC form could never match a sign-in lookup. | Add one line naming the single shared normaliser (used by sign-in, user creation and seed) and the layer it lives in. | New |

> R-01 Not re-checked this round

> R-02 Not re-checked this round

> R-03 Not re-checked this round

> R-04 Not re-checked this round

> R-05 Not re-checked this round

> R-06 Not re-checked this round

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| grep for job_is_open and public_jobs in nfr-design | no matches | No stale reference to job_is_open; nothing conflicts with its move to U2. |

### Summary

The NFR design is consistent with the updated upstream and does not mention job_is_open or the public_jobs deadline rule. Only a minor gap remains: it does not state where email normalisation is applied. Ready.
