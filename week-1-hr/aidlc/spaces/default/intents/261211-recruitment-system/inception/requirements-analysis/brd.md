# Business Requirements Document (BRD): Acme Digital Recruitment System

BMAD agent: Analyst (Mary)

Project: project-2, Recruitment · Client: Acme Digital (software company) · Sponsor: CTO
Related: `requirements.md` (functional and non-functional requirements with IDs FR1–FR8, NFR1–NFR14)

## 1. Executive Summary

Acme Digital's last hiring round for a backend engineer failed at every step: the post stayed open for two months past its deadline, the recruiter was left with 200 CVs (some fake, one empty, seven duplicates), a candidate went from Applied to Hired with no interview, an interviewer was double-booked, and four people received offers for two openings — one contract hire with permanent-employee terms.

The business needs a recruitment system that keeps every step in order: public job pages that close themselves, one recruiter screen showing every applicant and only allowed moves, interviews that never clash, and offer letters that pick the right terms.

## 2. Business Problem

| # | What went wrong (brief) | Business impact |
|---|---|---|
| P1 | Post not closed at the 15 March deadline; CVs kept arriving in April and May | Wasted screening time; unfair to on-time applicants |
| P2 | Images renamed to .pdf, an empty CV | Unreadable applications; manual clean-up |
| P3 | Seven people applied twice with the same email in different capitals | Duplicate screening; inflated applicant counts |
| P4 | A candidate went straight from Applied to Hired | Hire without assessment; no accountability |
| P5 | An interviewer booked at 10:00 and 10:30 the same morning | Missed or rushed interviews; poor candidate experience |
| P6 | Four offers for two openings | Over-commitment; offers withdrawn; reputational and legal risk |
| P7 | A contract hire's letter carried permanent terms | Wrong contractual commitments |

## 3. Business Objectives

| ID | Objective | Measure of success |
|---|---|---|
| BO1 | Job posts look after themselves | 0 applications accepted after the deadline (Dhaka time) or after all openings are filled |
| BO2 | Only clean, unique applications | 0 non-PDF/DOCX, empty or over-5 MB CVs accepted; 0 duplicate applications per person per job (case-insensitive email) |
| BO3 | Every hire follows the process | 0 applicants reach Hired without passing every step and an accepted offer; 100% of moves record who and when |
| BO4 | No interview clashes | 0 overlapping interviews for any interviewer or applicant; 0 weekend (Friday/Saturday) interviews |
| BO5 | Offers match openings and terms | Offers in force plus hires never exceed openings; 0 letters with clauses of the wrong employment type |
| BO6 | One place to see the pipeline | The recruiter sees every applicant and the count per step on one screen |

Each measure is verified by named automated tests (see requirements' acceptance criteria).

## 4. Stakeholders

| Stakeholder | Interest | Involvement |
|---|---|---|
| CTO (sponsor) | Ordered, traceable hiring; correct offers | Approves scope and outcomes |
| Recruiter | Less manual cleaning; one screen; correct offers | Primary user |
| Interviewer | A clear, clash-free schedule | User (own interviews only) |
| Job seeker | Find jobs easily; apply once without losing input; know when a job is closed | Public user, no account |

## 5. Scope

### In scope

1. Job management with automatic closing (deadline in Dhaka time, or all openings filled) and controlled reopening. (FR1)
2. Public job list and job pages with search and filters kept in the URL, working on phones and in Bangla. (FR2)
3. Public application with one application per person per job and real PDF/DOCX CVs up to 5 MB. (FR3)
4. Applicant pipeline Applied → Screening → Interview → Offer → Hired with Rejected and Withdrawn exits, only allowed moves, full audit trail. (FR4)
5. Interview scheduling with no clashes and no weekend interviews. (FR5)
6. Offer letters built from a minimal clause catalogue picked by employment type, with an opening limit. (FR6)
7. Sign-in for recruiters and interviewers with role-based access. (FR7)
8. Migrations and seed data so the system can be tried at once. (FR8)

### Out of scope

Requisition approval, email, candidate accounts, scorecard templates, a Kanban board (brief); additional employment types, a configurable clause rule engine, salary-threshold clauses, Admin or Hiring Manager roles, CV parsing, public-holiday calendars, an applicant phone field (approved decisions).

## 6. Business Rules

| ID | Rule | Source |
|---|---|---|
| BR1 | A job closes at the end of its deadline date in Dhaka time (00:00 Dhaka on the next day = 18:00 UTC on the deadline date), never earlier. | Brief 01 |
| BR2 | A job closes as soon as hired applicants equal openings. | Brief 01; decision Q2 |
| BR3 | A closed job may be reopened only with openings remaining and a future deadline. | Decision Q18 |
| BR4 | One application per person per job; emails compared case-insensitively; no re-applying after Rejected or Withdrawn. | Brief 03; decision Q17 |
| BR5 | A CV must truly be PDF or DOCX (by content) and 1 byte to 5 MB. | Brief 03 |
| BR6 | An applicant moves forward one step at a time; back one step only with a reason; a rejection may be undone to the previous step with a reason; Hired and Withdrawn are final. | Brief 04; decisions Q4, Q16 ("You decide") |
| BR7 | Every pipeline move records who, when, from, to and why, and cannot be changed. | Brief 04 |
| BR8 | Offer only after at least one completed interview; Hired only with an accepted offer. | Decision Q13; brief problem P4 |
| BR9 | Interviews never overlap for the same interviewer or applicant (back-to-back allowed) and never touch Friday or Saturday (Dhaka time). | Brief 05; decision Q6 |
| BR10 | Offer letters contain common clauses plus only the clauses of the offer's employment type (permanent or contract). | Brief 06; decisions Q8, Q9 |
| BR11 | Sent and accepted offers plus hires never exceed openings; declined, expired or withdrawn offers free their opening. | Decisions Q7, Q11 |
| BR12 | An application keeps the salary and employment type it was made under; an offer uses current terms and warns when they differ. | Decision Q5 ("You decide") |
| BR13 | Moving an applicant back from Offer to Interview withdraws the open offer and records both events. | Decision Q14 |
| BR14 | Users see only their own records: interviewers only their own interviews; anything else answers 404. | HR module rule |
| BR15 | Working days are Sunday to Thursday; dates and deadlines are judged in Dhaka time; times are stored in UTC. Applied through BR9 (no Friday or Saturday interviews); deadlines and offer expiry are calendar dates, not shifted by weekends. | HR module rule (NFR3, FR5.3) |
| BR16 | Names, letters and searches work in Bangla and English. | HR module rule |
| BR17 | Rejecting or withdrawing an applicant withdraws their open offer (Draft, Sent or Accepted) and frees any reserved opening; moving back from Offer withdraws a Draft offer too; every change is audited and an opening is never counted twice. | Decision Q21 (revision) |
| BR18 | Only recruiters cancel or reschedule interviews; a reschedule repeats every clash and weekend check; scheduled interviews are cancelled when the applicant leaves the Interview step; an interview cannot be marked completed before its scheduled end. | Decision Q22 (revision) |
| BR19 | Closing a job stops new applications only; existing applicants continue through the pipeline within the opening limit. A past deadline is refused when publishing or changing a deadline. | Decision Q23 (revision) |
| BR20 | An offer cannot be sent with an expiry date that has already passed (Dhaka date). An Accepted offer does not expire. | Decisions Q24, Q26 |
| BR22 | An interview cancellation reason is optional; when given it is recorded in the audit trail. | Decision Q26 |
| BR21 | Applications collect full name, email and CV only (no phone); every text field has a length limit counted in Unicode characters. | Decision Q25 (revision) |

## 7. High-Level Business Process

```mermaid
flowchart LR
  A[Recruiter publishes job] --> B[Job seeker searches and applies]
  B --> C[Applied]
  C --> D[Screening]
  D --> E[Interview: scheduled without clashes, completed by interviewer]
  E --> F[Offer: built from clauses, within openings]
  F --> G[Hired]
  C & D & E & F --> R[Rejected]
  C & D & E & F --> W[Withdrawn]
  G --> H{Hired = openings?}
  H -- yes --> X[Job closes]
```

Text fallback: the recruiter publishes a job; job seekers search and apply; each applicant moves Applied → Screening → Interview → Offer → Hired, or exits as Rejected or Withdrawn from any active step; when hires reach the number of openings the job closes. The job also closes at its deadline.

## 8. Assumptions and Constraints

- Single company, local deployment only, no hosted environment.
- Currency BDT; Dhaka time UTC+6 all year; no public-holiday calendar.
- No email: the recruiter records offer responses and withdrawals.
- Tech stack chosen at the architecture stage and recorded in the SRS.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Time-zone errors close jobs early or late | Medium | High | Store UTC, judge in Dhaka time; boundary tests at 23:59:59 / 00:00:00 Dhaka and 17:59 / 18:00 UTC |
| Simultaneous requests break limits (duplicates, clashes, offers) | Medium | High | Database constraints and locking; concurrency tests |
| Fake files pass as CVs | Medium | Medium | Check file content signatures, not names |
| Bangla text breaks search or printing | Medium | Medium | UTF-8 end to end; Bangla test data in every layer |
| Scope creep (clause engine, extra roles) | Medium | Medium | Out-of-scope list approved by the person |

## 10. Approval

Decisions Q1–Q20 (BMAD Analyst session) and Q21–Q26 (revision and approval clarifications) are approved business decisions made by the person; they are not requirements from the original brief. Their choices and reasons are recorded in the SRS when it is created.
