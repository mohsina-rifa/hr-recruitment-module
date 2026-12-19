# Logical Components: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `functional-spec.md`, `rules.md`, `entities.md`, `tech-stack-decisions.md`, `components.md` (Follow-ups), `contract-summary.md` (C3, C7, C8, C9, C10), the U3 NFR requirement files.

## Components

| Component | What it holds | Depends on |
|---|---|---|
| Follow-ups model | FollowUp table: id, lead, owner, kind, status, scheduled_at (UTC whole minute), note, outcome, reason, completed_at, created_at; partial unique index on PLANNED (owner, Dhaka date, minute); terminal-row trigger | Leads (key), Accounts (key) |
| Follow-up services | plan and reschedule: lock_lead, then lock_planned for the owner (BR3.5, BR3.9). Done and cancel: lock_lead, then the one follow-up row (BR3.7, BR3.8). Each runs inside one transaction | domain_shared (locks, time_core), History (write_event) |
| Follow-up views and serializers | Plan, Done, cancel, reschedule routes and their screens; server-side checks of kind, date, time, note, outcome, reason | Accounts (require_role, require_owner), Follow-up services, Paging helper |
| Reassignment move (in Leads) | Moves the old owner's Planned rows to the new owner, or refuses with 409 listing every clash; runs inside the U2 reassign transaction | Follow-up services (lock_planned), History |
| Lock helpers (domain_shared) | lock_lead (U2) and lock_planned (U3): select_for_update, ascending id order; both raise outside a transaction | Database |
| Time helper (domain_shared) | UTC to Dhaka conversion, date and minute, past-time check at the minute | Framework |
| History | LeadEvent writes for PLANNED, DONE, CANCELLED, RESCHEDULED and reassignment moves; write_event inside the caller's transaction | Nothing in the application |
| Paging helper | Shared page-of-50 helper (U2), reused for the follow-up list | Framework |

## Not in U3

- The worklist (U4) and the history read (U5).

## Requirement IDs traced to this design

NFR1.1 (concurrency: lock order, partial unique index), NFR2.1 (access and terminal lock), NFR3.1 (server-side input checks), NFR4.1 (Dhaka time and UTC storage), NFR5.1 (migrations and health checks), NFR6.1 (coverage reports), NFR7.1 (paged follow-up list), NFR8.1 (Unicode text fields), NFR9.1 (375 px and keyboard use), NFR10.1 (log filter), NFR11.1 (made-up seed text). NFR8 is covered by R3.7, which stores Bangla text unchanged.
