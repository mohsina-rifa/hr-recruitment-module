# Bolt Plan

BMAD agent: Product Owner (Sarah)

A **Bolt** is one build pass over a piece of the work that ends in something that runs. The plan is built from `unit-of-work.md`, `unit-of-work-dependency.md`, `unit-of-work-story-map.md`, `stories.md`, `requirements.md`, `components.md`, `contract-summary.md` and `team-practices.md`. There are six Bolts, one per Unit, built one after another in the main checkout. There is no walking skeleton, meaning no thin end-to-end slice built first (`team.md`).

## Rules for every Bolt

- **Order of work in each Bolt:**
  1. Write the acceptance scenarios, each named after its criterion.
  2. Write the code until those scenarios pass.
  3. Write unit tests for the business rules.
  4. Run the whole suite with `make test`, then `make lint`.
- **Coverage floors:** API at least 80%, web at least 65%.
- **Code limits:** complexity of 15 or less, and less than 5% duplication.
- **Time rules:**
  - `core/time.py` holds the only copy of the time helpers.
  - Every time-dependent rule takes `now` as an argument.
  - Cross-area imports go inside functions (ADR-002, Contract Design).
- **Deferred criteria:** a Bolt is done with its deferred criteria carried forward. The Bolt named in the Deferred Test Dependencies table writes their tests (QA checkpoints, Deferred Criteria Closure).
- **Commits:** the person commits each typed step. `main` stays working after every commit.

## Bolt 1: u1-foundation (U1)

- **Units:** U1 u1-foundation. Stories US1.1 to US1.5.
- **Walking skeleton:** no.
- **Done when:**
  - The QC1 criteria pass, except the four deferred ones (AC1.1.1, AC1.1.2, AC1.4.7 and AC1.5.1), which have their interim tests.
  - `docker compose up` starts the app and the database.
  - `make install`, `make test` and `make lint` pass.
  - `app/openapi.yaml` matches the code.
  - The import-cycle test passes, including the seed command (R-07).
  - The zero-count `hired_count` and `reserved_count` exist and are tested.
- **Proves:** the stack, the one test command, session sign-in with 401 and 403, CSRF on anonymous writes, and the single clock and Dhaka cutoff work together.
- **Demo:** a recruiter signs in, creates a draft job, and publishes it with today's Dhaka date.

## Bolt 2: u2-public-jobs (U2)

- **Units:** U2 u2-public-jobs. Stories US2.1 to US2.5.
- **Walking skeleton:** no.
- **Done when:**
  - The QC2 criteria pass, except AC2.3.5, AC2.4.5 and AC2.5.3, which have their interim tests.
  - The named tests for AC1.1.1, AC1.4.7 and AC1.5.1 now pass.
- **Proves:** search in Bangla and English, filters kept in the URL, and closing at 00:00 Dhaka with no background job.
- **Demo:** a job seeker searches and filters the public list, and a job disappears at its deadline.

## Bolt 3: u3-apply (U3)

- **Units:** U3 u3-apply. Stories US3.1 to US3.4.
- **Walking skeleton:** no.
- **Done when:** the QC3 criteria pass, except AC3.2.2 and AC3.2.3, which have their interim tests.
- **Proves:** real PDF and DOCX checks, one application per job per normalised email, and the CV is cleaned up when the transaction fails.
- **Demo:** a job seeker applies with a CV. A fake PDF and a second application are both refused, and the form keeps its answers.

## Bolt 4: u4-pipeline-screen (U4)

- **Units:** U4 u4-pipeline-screen. Stories US4.1 to US4.9.
- **Walking skeleton:** no.
- **Done when:**
  - The QC4 criteria pass, except AC4.3.6, AC4.4.2, AC4.6.5 and AC4.6.6, which are carried forward.
  - AC2.4.5, AC3.2.2 and AC3.2.3 are closed.
  - The real `hired_count` replaces the zero version and is tested.
- **Proves:** the pipeline rules, `version` returning 409 on a stale move, `try_again` on a deadlock or lock timeout, and the recruiter screen with its loading, empty and error states.
- **Demo:** a recruiter moves an applicant through the steps, and a stale move from a second tab is refused.

## Bolt 5: u5-interviews (U5)

- **Units:** U5 u5-interviews. Stories US5.1 to US5.6.
- **Walking skeleton:** no.
- **Done when:**
  - The QC5 criteria pass.
  - AC4.3.6, AC4.4.2 and AC4.6.5 are closed.
- **Proves:** the exclusion constraints stop clashes across jobs, including simultaneous requests. Fridays and Saturdays in Dhaka are refused.
- **Demo:** a recruiter schedules an interview. A clashing slot and a Friday slot are refused, and the interviewer completes the interview.

## Bolt 6: u6-offers (U6)

- **Units:** U6 u6-offers. Stories US6.1 to US6.10.
- **Walking skeleton:** no.
- **Done when:**
  - The QC6 criteria pass.
  - AC1.1.2, AC2.3.5, AC2.5.3 and AC4.6.6 are closed.
  - The real `reserved_count` follows the SRS reservation rule: Sent offers count until their cutoff, plus Accepted offers whose applicant isn't yet Hired, with no double counting.
  - A test checks that no zero-count version remains.
  - The release check on a fresh clone passes.
- **Proves:** the opening limit holds under simultaneous sends, accepts, hires and openings edits, offers expire at 00:00 Dhaka, and the bilingual letter prints.
- **Demo:**
  - A recruiter sends an offer, and a second offer on the last opening is refused.
  - The offer is accepted, the applicant is hired, and the job shows as full.
