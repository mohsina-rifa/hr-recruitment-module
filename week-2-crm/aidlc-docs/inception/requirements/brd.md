# Business Requirements Document (BRD): CRM Project 2, Sales Follow-ups

BMAD agent: Analyst (Mary)

## 1. Purpose

Acme Tees salespeople promise customers a call and then forget it. Last month three customers waited and bought from another shop. This tool keeps every planned call and meeting visible, so each salesperson knows whom to call and when, and the manager can see gaps and hand leads over when someone is away.

## 2. Business goals

| ID | Goal | Measure |
|---|---|---|
| G1 | No planned follow-up is forgotten | Overdue follow-ups are visible on the salesperson's screen the next day |
| G2 | The manager sees who is behind | Manager screen shows Overdue and Done-this-week counts per salesperson |
| G3 | A lead can change hands without losing its calls | A reassignment moves every Planned follow-up, or is refused in full |
| G4 | Every lead has a traceable record | Each lead's history lists every change with who did it and when |

## 3. Stakeholders

| Stakeholder | Role in the tool | Main need |
|---|---|---|
| Salesperson | Plans and records follow-ups on own leads | See whom to call and when; record outcomes |
| Sales manager | Creates and assigns leads; sees all | See gaps, reassign leads, see counts and history |
| Trainer or assessor | Checks the delivered project | Runs the project locally from a fresh clone |

## 4. Business rules

| ID | Rule | Source |
|---|---|---|
| BR1 | A lead belongs to one salesperson at a time | Paper, item 01 |
| BR2 | A follow-up cannot be planned in the past (Dhaka time) | Paper, item 02 |
| BR3 | One salesperson cannot have two Planned follow-ups at the same Dhaka date and minute; this includes meetings and concurrent requests | Paper, item 02; decision 1 |
| BR4 | A follow-up is Planned, then Done (with outcome) or Cancelled (with reason); Done and Cancelled are final | Paper, item 03 |
| BR5 | Salespeople manage follow-ups on their own leads only; managers view all records and create, assign and reassign leads, but do not manage follow-ups; salespeople cannot create leads | Paper, item 05; revision 2 |
| BR6 | The manager can reassign a lead; its Planned follow-ups move with it, atomically; a conflicting transfer is refused in full, and the manager sees the conflicting follow-up's ID, time and owner; Done and Cancelled stay with the original owner | Paper, item 05; decisions 5 to 7; R-09 |
| BR7 | All dates are in Dhaka time (UTC+6); a follow-up can be moved, and the old date is kept | Paper, item 06 |
| BR8 | Overdue, Today and Upcoming follow Dhaka calendar days; an Overdue follow-up may only be rescheduled to a future time | Paper, item 04; decision 4; R-10 |
| BR9 | Weekly Done counts use a seven-day window, Sunday 00:00 to the next Sunday 00:00 Dhaka time, every day included, by completion timestamp | Paper, item 07; decision 10; revision 2 |
| BR10 | History of each lead is append-only: calls, moves, hand-overs, with who and when | Paper, item 08 |

## 5. Business scope

In scope: leads, planned follow-ups (calls and meetings), Overdue/Today/Upcoming views, reassignment, Dhaka time handling, per-salesperson numbers, lead history.

Out of scope (paper): automatic assignment, teams, SMS, emails, quotations.

## 6. Constraints

- Local execution only: no hosted deployment and no CI pipeline in this intent.
- The detailed spec linked in the paper is on another machine and cannot be read; the paper's eight requirements are the baseline.
- The stack is not chosen yet; it is decided at the Architect stage.

## 7. Risks

| Risk | Effect | Response |
|---|---|---|
| Two requests book the same slot together | Double booking | One transaction and a database constraint (requirement NFR1) |
| Clash check against the wrong schedule | A double booking slips through | The check always uses the lead owner's schedule (FR2.3) |
| Detailed spec differs from the paper | Rework | Confirm once the spec can be read |

## 8. Approval

Status: approved at the Requirements Analysis gate, with R-09 and R-10 added (2026-12-18). The PRD follows in the next step.
