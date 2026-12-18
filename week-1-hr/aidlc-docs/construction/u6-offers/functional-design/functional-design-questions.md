# Functional Design Questions — u6-offers

BMAD agent: Architect (Winston)

The SRS v1.1, FR6, and stories US6.1–US6.10 already settle these points, so they are not asked again:
- the offer states;
- the opening limit and the reservation rule;
- expiry at 00:00 Dhaka;
- one open offer per application;
- automatic withdrawal and hiring;
- the clause groups;
- the printable letter.

Only the choices below are still open.

## Question 1: Where the recruiter works with offers
AC6.1.7 and AC6.1.9 need an offers panel, and AC6.7.6 needs a paged list of a job's offers.

A) Each applicant at Offer on the Applicants page gets an Offers button. It opens a panel with that applicant's offers and the Create, Send, Record response and Withdraw actions. A new Offers page lists the job's offers, paged and filterable by status, with links to each letter. (Same pattern as U5's Schedule button and Interviews page.)
B) The Applicants page panel only, with no separate Offers page. The paged list is available through the API only.
C) A separate Offers page only, where the recruiter picks the applicant.
X) Other (please specify)

[Answer]: A

## Question 2: What a recruiter can change on a Draft offer
AC6.3.4 says the expiry date of a Draft can be changed. The salary and employment type are taken from the job when the offer is created (FR6.2).

A) The expiry date only. The salary and type always stay the job's values from when the offer was created. To change the terms, withdraw the Draft and create a new offer.
B) The expiry date and the salary (the type stays the job's).
X) Other (please specify)

[Answer]: A

## Question 3: When the expiry date is set
FR6.5 checks the expiry date when the offer is sent.

A) The date is optional when the offer is created and required when it is sent (422 naming `expires_on` if it is missing or before today in Dhaka).
B) The date is required when the offer is created.
X) Other (please specify)

[Answer]: A

## Question 4: Withdrawing an offer directly (AC6.10.7)
A) The recruiter can withdraw a Draft, Sent or Accepted offer, with a required reason (up to 500 characters, like the other reasons). The reason is kept in the audit trail.
B) The same, without a reason.
X) Other (please specify)

[Answer]: A

## Question 5 (follow-up): Which salary goes into the offer
The SRS gives an offer one `salary` figure, but a job has a salary range (`salary_min` to `salary_max`).

A) The recruiter enters the salary when creating the offer. It must lie inside the job's current range (422 naming `salary` otherwise). The form shows the range.
B) The offer takes the job's current `salary_max`.
C) The offer takes the job's current `salary_min`.
X) Other (please specify)

[Answer]: A
