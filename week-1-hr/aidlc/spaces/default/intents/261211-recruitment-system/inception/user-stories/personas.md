# Acme Digital Recruitment System — Personas

BMAD agent: UX Expert (Sally)

Project: project-2, Recruitment · Written from the BMAD front-end spec template's "Overall UX Goals & Principles" section, as the assignment's personas document.

Sources: `requirements.md` (roles, FR1–FR8, NFRs), `brd.md`, `prd.md` (UI design goals), `srs.md` v1.1 (pages and routes). The personas are invented examples that stand for the three roles the approved requirements allow (Q1); they add no new requirements.

## Target User Personas

### P1 — Job Seeker: Nusrat Jahan

| | |
|---|---|
| **Role** | Public user, no account (FR7.1, Q1) |
| **Context** | Recent graduate in Dhaka, looking for a first permanent job; mostly uses her phone; reads and types in both Bangla and English |
| **Goals** | Find open jobs that match her field, location and expected salary; apply once with her CV and know it worked |
| **Pain points** | Job sites that lose her answers when an upload fails; unclear deadlines; applying to a job that has already closed |
| **What the system gives her** | Search and filters kept in the link so she can share or bookmark a search (FR2.6); a clear "closed" or "full" notice with no apply button (FR2.7); the CV checked in the browser before upload and every answer kept if anything fails (FR3.5); a clear refusal if she applies twice (FR3.2) |
| **Pages** | Public job list `/`, job page with apply form `/jobs/{id}` |
| **Key scenarios** | Searches in Bangla; applies at 23:50 Dhaka time on the deadline date (accepted); tries a photo renamed to `.pdf` (refused, answers kept) |

### P2 — Recruiter: Tanvir Ahmed

| | |
|---|---|
| **Role** | Recruiter, signs in (FR7.1) |
| **Context** | Acme Digital HR recruiter handling several open jobs at once, on a laptop during the working week (Sunday to Thursday) |
| **Goals** | Publish jobs, move applicants through the pipeline, schedule interviews without clashes, and send offers within the number of openings |
| **Pain points** | Losing track of who is at which step; double-booking an interviewer; sending more offers than there are openings; offer letters with wrong clauses |
| **What the system gives him** | One screen with panels for applicants, jobs, interviews and offers (PRD UI goals); per-step counts and only the allowed moves for each applicant (FR4.9); clear 409 messages naming the clash or the limit (FR4.3, FR5.2, FR6.6); a warning when the job's salary or type changed since the application (FR6.3); a printable letter with the right clauses (FR6.2, FR6.8) |
| **Pages** | Sign-in `/login`, recruiter screen `/recruiter/`, printable letter `/recruiter/offers/{id}/letter` |
| **Key scenarios** | Moves an applicant back from Offer to Interview (open offer withdrawn automatically, FR4.6); tries to schedule on a Friday (refused, FR5.3); two recruiters move the same applicant at once (the second is told the applicant changed meanwhile, 409, FR4.8) |

### P3 — Interviewer: Farhana Islam

| | |
|---|---|
| **Role** | Interviewer, signs in (FR7.1) |
| **Context** | Senior engineer who interviews a few candidates a week alongside her own work |
| **Goals** | See only her upcoming interviews and record that each one took place, with a short note |
| **Pain points** | Tools that show too much; being asked to make hiring decisions she does not own |
| **What the system gives her** | "My interviews" listing only her own interviews (FR5.6, FR7.3); a Complete action that is available only after the interview's end time; no pipeline moves |
| **Pages** | Sign-in `/login`, `/my/interviews` |
| **Key scenarios** | Opens another interviewer's interview link (not found, FR7.3); tries to complete an interview before it ends (refused, FR5.6) |

## Usability Goals

Each goal is checked by the named tests; no time or speed targets are set, because the requirements set none.

1. **Answers are never lost:** any refused form keeps every value the user typed (FR3.5). Checked by a Playwright test per form.
2. **Only valid actions are offered:** the recruiter sees only allowed moves, and closed jobs show no apply button (FR4.9, FR2.7). Checked by UI and API tests.
3. **Every refusal says why, next to the field:** 422 messages appear beside the named field; 409 messages name the clash, limit or allowed moves (NFR1). Checked by API and UI tests.
4. **Usable on a phone and with the keyboard:** public pages and "My interviews" are readable at phone width, and every action works with the keyboard (assignment rules). Checked by the Playwright phone project and keyboard flows.
5. **Bangla works everywhere:** Bangla names and text are searched, shown and printed correctly (FR2.4, FR6.8). Checked with Bangla test data.

## Design Principles

1. **One clear task per view:** each page or panel serves one persona's task; nothing from another role appears.
2. **Show the rule's reason:** when the system refuses something, it says which rule and what is allowed instead.
3. **The server decides, the screen helps:** the browser pre-checks for convenience; the result shown is always the server's answer.
4. **Plain, consistent, local:** one stylesheet, real labels, Dhaka time and Bangla-ready fonts; no filler text, gradients or emoji icons.
5. **Works without surprises:** links keep searches and filters, reloads keep the view, and destructive actions ask for confirmation.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-11 | 0.1 | Personas, usability goals and design principles drafted | Sally (UX Expert) |
| 2026-12-11 | 1.0 | Approved by the person | Sally (UX Expert) |
