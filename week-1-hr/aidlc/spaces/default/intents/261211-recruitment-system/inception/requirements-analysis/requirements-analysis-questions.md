# Requirements Analysis Questions

BMAD agent: Analyst (Mary)

These questions were raised and answered in the BMAD Analyst brainstorming session with the person (project-2 brief), before this stage started. The answers are recorded as given; they are approved business decisions, not requirements from the original brief, and their reasons are carried to the SRS.

## Question 1: Who signs in?
A. Recruiter and Interviewer only; job seekers stay public users without accounts
B. Recruiter, Interviewer and an Admin
C. Recruiter, Interviewer and a Hiring Manager
X. Other (please specify)

[Answer]: A — no Admin or Hiring Manager roles unless the brief requires them.

## Question 2: When is an opening filled?
A. When an applicant reaches Hired
B. When an offer is accepted
X. Other (please specify)

[Answer]: A

## Question 3: Pipeline steps
A. Applied → Screening → Interview → Offer → Hired, with Rejected and Withdrawn as exits
B. Applied → Interview → Offer → Hired, with Rejected as the only exit
X. Other (please specify)

[Answer]: A — subject to the original brief.

## Question 4: Which moves are allowed, and who may undo one? (brief: "You decide")
A. Forward one step at a time; back one step with a mandatory reason; undo a rejection to the previous step with a mandatory reason; Hired is terminal; every transition audited
B. Any move allowed for recruiters, audited
X. Other (please specify)

[Answer]: A

## Question 5: What happens to existing applications when a published job's salary or type changes? (brief: "You decide")
A. Each application keeps a snapshot of the salary and employment type it was made under; offers use the current job terms with an explicit warning when they differ from the snapshot
B. Applications follow the current job terms with no record of the old ones
X. Other (please specify)

[Answer]: A

## Question 6: Interviews on the weekend
A. Refuse any interview that overlaps any part of Friday or Saturday, Dhaka time
B. Allow with a warning
X. Other (please specify)

[Answer]: A

## Question 7: Offer limit
A. Active offers plus hired applicants never exceed the job's openings, enforced under concurrent requests; declined, expired or withdrawn offers release their opening
B. No limit
X. Other (please specify)

[Answer]: A

## Question 8: Employment types
A. Permanent and contract only (the two the brief names)
B. Add intern and part-time
X. Other (please specify)

[Answer]: A

## Question 9: Offer clause catalogue
A. Minimal seeded set: common clauses, permanent-only clauses and contract-only clauses, picked by employment type; no configurable rule engine
B. A configurable condition and rule engine
X. Other (please specify)

[Answer]: A

## Question 10: Offer lifecycle and who records the candidate's response
A. The recruiter records it; offer states Draft → Sent → Accepted / Declined / Expired / Withdrawn; Accepted allows the move to Hired
B. Candidates respond through a link
X. Other (please specify)

[Answer]: A

## Question 11: When does an offer reserve an opening?
A. Sent and Accepted offers reserve an opening; Draft does not; an Accepted offer keeps its reservation until the applicant becomes Hired, without counting the opening twice
B. From Draft onward
X. Other (please specify)

[Answer]: A

## Question 12: Offer expiry
A. Each offer has an expiry date (Dhaka time); it is expired from the next Dhaka midnight
B. No expiry
X. Other (please specify)

[Answer]: A

## Question 13: Moving an applicant to Offer
A. Only after at least one completed interview
B. Any time from Interview
X. Other (please specify)

[Answer]: A

## Question 14: Moving back from Offer to Interview while an offer is open
A. The open offer is withdrawn automatically, releasing its opening; both the withdrawal and the pipeline move are recorded in the audit trail
B. Refuse the move until the recruiter withdraws the offer
X. Other (please specify)

[Answer]: A

## Question 15: What can an Interviewer do?
A. See only their own interviews and mark them completed with a short note; no pipeline moves; no scorecards
B. Also move applicants in the pipeline
X. Other (please specify)

[Answer]: A

## Question 16: Withdrawn applicants
A. The recruiter records the withdrawal with a reason; Withdrawn is final
B. Withdrawn can be undone
X. Other (please specify)

[Answer]: A

## Question 17: Applying again after Rejected or Withdrawn
A. Not allowed: one application per person per job
B. Allowed
X. Other (please specify)

[Answer]: A

## Question 18: Job lifecycle
A. Draft → Published → Closed; closes automatically at the deadline or when every opening is filled; a recruiter may reopen only when openings remain and with a valid future deadline
B. No reopening
X. Other (please specify)

[Answer]: A

## Question 19: Salary shape
A. A minimum–maximum range in BDT; the salary filter matches jobs whose range overlaps the searched range
B. A single figure
X. Other (please specify)

[Answer]: A

## Question 20: Interview times
A. Start and end time, end after start, entered and shown in Dhaka time and stored in UTC; no working-hours limit beyond the weekend rule
B. Fixed one-hour slots
X. Other (please specify)

[Answer]: A

## Question 21: Open offers when an applicant is rejected, withdrawn or moved back from Offer (revision, finding R-01)
A. Rejected or Withdrawn invalidates the active offer and releases its opening; moving back from Offer also invalidates a Draft offer; all changes audited; the opening is never counted twice
B. Leave the offer as it is
X. Other (please specify)

[Answer]: A — "Rejecting or withdrawing an applicant must invalidate their active offer and release the reserved opening. Moving backward from Offer must also invalidate any draft offer. Audit all changes and prevent double-counting."

## Question 22: Cancelling, rescheduling and completing interviews (revision, finding R-02)
A. Only recruiters cancel or reschedule; rescheduling repeats all clash and weekend checks; scheduled interviews are cancelled when the applicant leaves the Interview step; an interview cannot be marked completed before its scheduled end time
B. Interviewers may also cancel their own interviews
X. Other (please specify)

[Answer]: A

## Question 23: Closed jobs and past deadlines (revision, finding R-03)
A. Closing a job stops new applications only; existing applicants continue through the pipeline subject to the opening limit; past deadlines are refused when publishing or changing a deadline
B. Closing a job freezes its pipeline
X. Other (please specify)

[Answer]: A

## Question 24: Offer expiry validation (revision, finding R-04)
A. An offer cannot be sent with an expiry date that has already passed (Dhaka date)
B. No validation
X. Other (please specify)

[Answer]: A

## Question 25: Phone field, input limits and working days (revision, finding R-05)
A. Remove the phone field (not in the brief); set reasonable length limits per field; trace the working-day rule to its business rules and acceptance criteria
B. Keep an optional phone field
X. Other (please specify)

[Answer]: A

## Question 26: Cancellation reasons and Accepted-offer expiry (approval clarification, findings R-06, R-07)
A. Interview cancellation reasons are optional (recorded when given); Accepted offers do not expire
B. Cancellation reasons mandatory; Accepted offers expire too
X. Other (please specify)

[Answer]: A — R-08 (ID order) accepted as cosmetic; no scope change.
