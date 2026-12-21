# Logical Components: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `functional-spec.md`, `rules.md`, `entities.md`, `components.md` (Worklist), `tech-stack-decisions.md`, the U4 NFR requirement files (NFR2.1, NFR3.1, NFR4.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1).

## Components

| Component | What it holds | Depends on |
|---|---|---|
| Worklist service | Builds the three groups for the caller: reads the Dhaka day, filters PLANNED rows of the caller, groups by Dhaka day, sorts, pages | FollowUp model (U3), time_core (Dhaka day), paging helper (U2) |
| Worklist views | GET `/api/worklist` (role check, `page` check) and the worklist screen | Accounts (require_role), worklist service |
| Worklist screen | Three sections, rows with Done, Cancel and Reschedule, plain text for empty groups | Worklist views; U3 follow-up controls |
| Time display helper | Dhaka label for every shown time (extended in U4) | time_core (U1) |

## Not in U4

- The team views and the history read (U5).

## Requirement IDs traced to this design

NFR1.1 (read only; reuses the U3 locks), NFR2.1 (caller-only queryset), NFR3.1 (page check), NFR4.1 (Dhaka day as a UTC range), NFR5.1 (no migration), NFR6.1 (coverage reports), NFR7.1 (paged groups), NFR8.1 (Unicode text), NFR9.1 (375 px and keyboard), NFR10.1 (log filter), NFR11.1 (made-up seed text).
