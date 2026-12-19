# Logical Components: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `functional-spec.md`, `rules.md`, `components.md` (Leads, History), `contract-summary.md` (C2, C7, C8, C9, C10), the NFR requirement files.

## Components

| Component | What it holds | Depends on |
|---|---|---|
| Leads | Lead model; create, list, detail and reassign views; serializers; lead queryset by role | Accounts (role and owner checks), History (write service), domain_shared (`lock_lead`) |
| History | LeadEvent model; the write service `write_event(lead_id, actor_id, event_type, detail)` called inside the caller's transaction | Nothing in the application (lead and user held as keys) |
| Paging helper | One shared page-of-50 helper used by the lead list; reused by U4 and U5 | Framework |
| Seed command (extended) | Creates sample leads when none exist, owned by the seed salespeople | Accounts, Leads |
| Lead screens | Create form (manager), list, detail with the reassign control | Base layout (U1), the Leads API |

## Boundaries

- Leads writes history only through the History write service, never directly to the table (C8).
- History does not call Leads. `lead_id` is held as a key.
- The reassign path in U2 changes only the lead. U3 changes it to call FollowUps (C7) inside the same transaction, so the call point is a single function that U3 extends.
- U2 builds nothing that U1 already owns: error handler, log filter, role checks, Dhaka core, lock helper signature.

## Failure domains

- A failure in the create or reassign transaction rolls back the lead change and its event together. No other component is affected.

## Approved NFR coverage (sub-IDs from requirements.md)

| Sub-ID | Approved NFR | Covered by in U2 |
|---|---|---|
| NFR1.1 | NFR1 concurrency | reliability-design.md |
| NFR2.1 | NFR2 access control | security-design.md |
| NFR3.1 | NFR3 input and errors | security-design.md |
| NFR4.1 | NFR4 time storage | reliability-design.md |
| NFR5.1 | NFR5 local run | reliability-design.md |
| NFR6.1 | NFR6 coverage | observability-design.md |
| NFR7.1 | NFR7 lists | performance-design.md |
| NFR8.1 | NFR8 names and text | reliability-design.md |
| NFR9.1 | NFR9 screen | performance-design.md |
| NFR10.1 | NFR10 logs | observability-design.md |
| NFR11.1 | NFR11 secrets | security-design.md |
