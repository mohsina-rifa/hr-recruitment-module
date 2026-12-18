# Functional Design Questions — u5-interviews

BMAD agent: Architect (Winston)

The stories, the SRS and earlier Units already settle these points, so they are not asked here:

- **Data and states:** an interview has one interviewer, start and end entered in Dhaka time and stored in UTC, and an end after its start. Its states are Scheduled → Completed or Cancelled.
- **Clash rules:** two interviews clash when their half-open times overlap, for the same interviewer or for the same applicant. The same applicant means the same normalised email across jobs. Database exclusion constraints are the final judge, and a race answers 409. Cancelled interviews free their slot.
- **Working days:** any part of Friday or Saturday in Dhaka time is refused with 422 naming the time field.
- **Reschedule:** new times or a new interviewer repeat every check, ignoring the interview's own old slot.
- **Cancel:** the reason is optional, at most 500 characters, and is audited.
- **Complete:** the interviewer completes only at or after the end time. The note is at most 1,000 characters.
- **Pipeline:** leaving Interview cancels the Scheduled interviews, and Interview → Offer needs a Completed interview.
- **Endpoints:** the SRS defines them (`/interviews`, `/interviews/{id}`, `/interviews/{id}/cancel`, `/my/interviews`, `/my/interviews/{id}/complete`, `/users?role=interviewer`).
- **Screens:** they follow the U2 and U4 pattern: server-rendered first rows, then Alpine and the API.

## Q1. Where does a recruiter schedule an interview?

A. On the Applicants page: an applicant at Interview gets a "Schedule interview" button that opens a dialog (interviewer, start, end). A new Interviews page lists every interview, with Reschedule and Cancel on each row.
B. Only on the new Interviews page, with a "Schedule interview" form where the recruiter first picks an applicant at Interview.
C. Both: the button on the Applicants page, and a schedule form on the Interviews page.
X. Other (please specify)

[Answer]: A

## Q2. How is the recruiter's Interviews list ordered and filtered?

A. Upcoming Scheduled interviews first, soonest first, then the rest. Filters by status and interviewer, kept in the link like the other panels.
B. All interviews by start time, newest first, with no filters.
C. Soonest first, with filters by status, interviewer and job.
X. Other (please specify)

[Answer]: A

## Q3. How is the interviewer's "My interviews" ordered?

A. Scheduled interviews first, soonest first, then Completed and Cancelled ones, newest first.
B. Every interview by start time, soonest first.
C. Only Scheduled interviews by default, with a switch to show past ones.
X. Other (please specify)

[Answer]: A

## Q4. Is the completion note required?

The requirement says the interviewer marks an interview completed "with a short note".

A. Required: completing without a note (or with only spaces) answers 422 naming `note`.
B. Optional: an empty note is allowed and stored as empty.
X. Other (please specify)

[Answer]: A

## Q5. What are the interview length limits?

The stories set none.

A. No extra limit beyond end after start and no Friday or Saturday. The weekend rule already caps an interview at Sunday 00:00 to Thursday 24:00 Dhaka time.
B. At least 15 minutes and at most 8 hours, with 422 naming `ends_at` outside that.
C. No interview in the past: a start before now answers 422 naming `starts_at`. There is no length limit.
X. Other (please specify)

[Answer]: A
