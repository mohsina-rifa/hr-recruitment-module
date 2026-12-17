# Functional Design — Questions (u1-foundation)

BMAD agent: Architect (Winston)

Each question below is already settled by the approved SRS v1.1 (Data Models, API Specification, Backend Architecture, Time Handling, Error Handling) and the acceptance criteria of US1.1–US1.5. The approved answer is recorded instead of asking it again.

### Question 1: Who signs in and how are roles held?
A. A custom user model from the first migration, with `role` set to `recruiter` or `interviewer`; the email is unique and lower-cased; sessions are used, and job seekers have no account
B. Django groups
X. Other (please specify)

[Answer]: A. SRS Data Models, User.

### Question 2: Job field limits
A. Title up to 150 characters; description up to 10,000; department and location up to 100; employment type `permanent` or `contract`; salary_min ≤ salary_max, both whole BDT ≥ 0; openings ≥ 1; deadline is a Dhaka calendar date
X. Other (please specify)

[Answer]: A. SRS Data Models, Job; AC1.4.2–AC1.4.12.

### Question 3: Deadline rule on publish and edit
A. Publishing, or changing the deadline of a Published job, needs a deadline Dhaka date of today or later, judged with the `now` passed in
X. Other (please specify)

[Answer]: A. AC1.5.1–AC1.5.3; the person's rule on 2026-12-15 that `now` is passed explicitly.

### Question 4: Seed behaviour
A. Idempotent and never destructive: it creates only what is missing, keeps edits, and imports each area's seed inside the command (R-07). U1 seeds users and jobs; later Units add their own data
X. Other (please specify)

[Answer]: A. AC1.1.2 and AC1.1.3; `unit-of-work.md`.

### Question 5: Error and edge cases
A. One error body; 401, 403, 404, 409, 422 and the 500 with a request id, as in the SRS mapping; the same 401 message for a wrong password and an unknown email; CSRF failure answers 403 with no session created
X. Other (please specify)

[Answer]: A. SRS Error Handling; AC1.2.3–AC1.2.5 and AC1.3.1–AC1.3.5.

### Question 6: Opening counts in U1
A. `hired_count(job_id)` and `reserved_count(job_id, now)` return 0 in U1; Jobs refuses openings below hired + reserved under the job row lock
X. Other (please specify)

[Answer]: A. `unit-of-work.md` (R-02); `contract-summary.md` C4 and C5.
