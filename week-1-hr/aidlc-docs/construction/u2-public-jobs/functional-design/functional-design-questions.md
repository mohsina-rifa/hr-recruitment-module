# Functional Design Questions — u2-public-jobs

BMAD agent: Architect (Winston)

U2 builds US2.1–US2.5 from `stories.md`. Already settled by the SRS and requirements, so not asked again: the deadline cutoff at 18:00 UTC on D, is-open computed on every read, keyword search over title and description with NFC normalisation and the input passed as plain text, page size default 20 and maximum 100, filters, sort and page in the URL, and reopen only with openings left and a deadline of today or later in Dhaka.

## Question 1
Which sort orders should the public job list offer in `ordering`?

A. Newest published first only (the default; no other choice)
B. Newest published first (default), and deadline soonest first
C. Newest published first (default), deadline soonest first, and highest salary first
X. Other (please specify)

[Answer]: A

## Question 2
How should the department and location filters match?

A. Exact match ignoring letter case, chosen from the values that open jobs actually have (shown as drop-down lists)
B. Contains match ignoring letter case, typed freely
C. Exact match ignoring letter case, typed freely
X. Other (please specify)

[Answer]: A

## Question 3
When a job seeker gives only one end of the salary range, what should happen?

A. Allowed: only a minimum lists jobs whose maximum is at least that; only a maximum lists jobs whose minimum is at most that
B. Refused: both ends are needed, 422 naming the missing salary field
X. Other (please specify)

[Answer]: A

## Question 4
What can the recruiter's "Close now" action close, and is it audited?

A. Only a Published job; closing a Draft or an already closed job answers 409. Closing writes an audit entry `job.closed` with who and when
B. As A, but no audit entry for closing (the SRS lists only publishing and reopening)
X. Other (please specify)

[Answer]: A

## Question 5
Which jobs can be reopened, and can reopening change the openings?

A. Any job that is closed (closed by hand, or Published but past its deadline cutoff). Reopen takes a new deadline only; openings change through the normal edit
B. As A, but reopen also accepts an optional new `openings`, checked under the job lock against hired + reserved
X. Other (please specify)

[Answer]: B

## Question 6
What should a job seeker see on the page of a job that is closed by deadline, closed by hand, or full?

A. The full job details, with a notice at the top in words ("Applications closed on 14 June" or "All openings are filled") and no apply form
B. Only the title and the notice, without the details
X. Other (please specify)

[Answer]: A
