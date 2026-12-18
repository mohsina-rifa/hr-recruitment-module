BMAD agent: Architect (Winston)

Infrastructure for U5, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only.

There is no hosted CI and no deployment pipeline (team.md Deployment). The local gate before every push stays U1's: `make lint`, `make audit` and `make test` (pytest ≥ 80%, Vitest ≥ 65%, Playwright). U5 adds its tests to the same suites.

- **pytest:**
  - AC-named scenario tests for US5.1–US5.6, plus AC4.3.6, AC4.4.2 and AC4.6.5;
  - unit tests for `weekend_field` covering AC5.3.1–AC5.3.7, and for the list order;
  - the two-thread clash race (NFR7.13), the real 5 s lock-wait test and the move-against-reschedule test (NFR7.14);
  - the rollback test for a failing cancellation inside a move (NFR12.15);
  - query-count tests (NFR9.6, NFR9.7);
  - log and audit tests (NFR6.11, NFR6.12), and the seed test run twice (NFR12.17).
- **Named pytest groups:** traceability points at these groups.
  - **Validation:**
    - naive datetimes, end not after start, and the weekend fields;
    - an empty reschedule body;
    - reason and note length, the required note, and Bangla text kept unchanged (NFR1.11, NFR3.1, NFR4.5, NFR14.5);
    - the 409 bodies for a clash, a wrong step and a status that is not Scheduled (NFR1.12).
  - **Access:**
    - 401, 403 and 404 on every endpoint and page, and the page redirect (NFR5.24, NFR5.25);
    - CSRF in the order 401, 403, `csrf_failed` on every write (NFR5.26);
    - the field set of the interviewer list and of interviews (NFR5.27);
    - markup shown as text (NFR5.28).
  - **Paging:** `page_size` 0 and 101 answer 422, and a page past the end falls back to page 1, on both lists (NFR8.7).
  - **Time:** stored in UTC and shown in Dhaka time (NFR2.5).
  - **All or nothing:** a failed reschedule keeps the old values and writes no audit entry (NFR12.14). DELETE on an interview answers 405, and deleting its application or interviewer is refused by PROTECT (NFR12.16).
  - **Pages and contract:** the page tests (NFR11.8, NFR11.9) and the U1 OpenAPI match test (NFR10.5). The lint, duplication and complexity limits run under `make lint` (NFR13.6).
- **Vitest:** the interviews panel, the My interviews script and the Schedule dialog in the applicants panel. The tests cover filters in the link; the loading, empty and error states; the 409 and 422 messages; and building the `+06:00` offset.
- **Playwright** (each test runs on desktop and on phone):
  - a recruiter schedules from the Applicants page, reschedules, and cancels with a reason;
  - a clash keeps the dialog open;
  - an interviewer completes an interview after its end;
  - My interviews works at 360 px and with the keyboard only.
- **Migrations:** the existing `makemigrations --check` test catches a missing Interviews migration. A test checks that both constraint names exist.
- **Audit:** `make audit` runs unchanged, since no dependency is added.
