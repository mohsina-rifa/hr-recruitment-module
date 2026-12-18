# CI/CD Pipeline — u6-offers

BMAD agent: Architect (Winston)

Infrastructure for U6, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only.

There is no hosted CI and no deployment pipeline (team.md Deployment). The local gate before every push stays U1's: `make lint`, `make audit` and `make test` (pytest ≥ 80%, Vitest ≥ 65%, Playwright). U6 adds its tests to the same suites.

- **pytest:**
  - AC-named scenario tests for US6.1–US6.10, plus AC1.1.2, AC2.3.5, AC2.5.3 and AC4.6.6;
  - unit tests for `offer_is_expired` at the cutoff, `clauses_for`, the snapshot warnings and the reservation rule (a Hired applicant with an Accepted offer counts once).
- **Named pytest groups:** traceability points at these groups.
  - **Validation:** salary outside the range, an unknown PATCH field, `expires_on` at send, the response value, the reason limits, and the 409 bodies (NFR1.13, NFR1.14).
  - **Access:**
    - 401, 403 and 404 on every endpoint and page, and the page redirects (NFR5.29);
    - CSRF in the order 401, 403, `csrf_failed` on every write (NFR5.30);
    - markup shown as text (NFR5.31);
    - 405 on clause writes (NFR5.32).
  - **Concurrency:**
    - two sends for the last opening (NFR7.16);
    - a send against an openings decrease (NFR7.17);
    - two creates, plus a direct-insert test of `one_open_offer` (NFR7.18);
    - a job lock held for more than 5 s (NFR7.15).
    Each runs with real connections in threads.
  - **Paging:** `page_size` 0 and 101 answer 422 on both lists (NFR8.8).
  - **Queries:** equal query counts for 1 and 20 offers, and the query count of a send (NFR9.8, NFR9.9).
  - **All or nothing:**
    - a failing audit write (NFR12.18);
    - a failing withdrawal inside a move (NFR12.19);
    - the expiry stored before a 409, with `transaction=True` (NFR12.20);
    - the seed run twice (NFR12.21);
    - the real counts after U6 (NFR12.22).
  - **Time:** the Dhaka date and the cutoff at 23:59:59 and 00:00:00 (NFR2.6).
  - **Pages and contract:**
    - the Bangla letter (NFR4.6);
    - the reason and salary limits (NFR14.6);
    - the panel, Offers page and letter page tests (NFR11.10, NFR11.11);
    - a Friday expiry date (NFR3.2);
    - the U1 OpenAPI match test (NFR10.6).
    The lint, duplication and complexity limits run under `make lint` (NFR13.7).
  - **Records:** log lines with ids only, and the audit details per action (NFR6.13, NFR6.14).
- **Vitest:** the offers panel and the Offers page. The tests cover the loading, empty, "no offers yet" and error states; the warning written in words; the 409 and 422 messages; and filters in the link.
- **Playwright** (each test runs on desktop and on phone):
  - a recruiter creates, sends and records Accepted from the Applicants page, then hires;
  - the letter page prints only the letter, with Bangla text;
  - a rejection withdraws the offer;
  - the panel works with the keyboard only.
