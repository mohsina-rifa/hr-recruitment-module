# Functional Specification: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `unit-of-work.md` (U2), `stories.md` (US2.1 to US2.4), `components.md` (Leads, History), `contract-summary.md` (C2, C7, C8, C9, sections 2 to 5), `requirements.md` (FR1.1, FR1.2, FR5.1 to FR5.3, FR8.1, A2, NFR1, NFR3, NFR7).
Source of truth here: the workflows and the lead state. Entities and rules are in `entities.md` and `rules.md`.

## 1. Scope of U2

- Stories this Unit implements: US2.1, US2.2, US2.3, US2.4.
- Builds: the Leads component (create lead, owner, reassignment of the lead, lead list and lead detail by role), the History table and its write service (events CREATED and REASSIGNED), the screens (lead create for managers, lead list by role, lead detail), and a few sample leads in the seed data.
- Does not build: follow-ups, the move of Planned follow-ups on reassignment (U3, US3.8), the Done or Cancelled owner rule (U3, US3.9), the worklist (U4), the history read and the append-only database triggers (U5).
- Uses from U1: sign-in, role and ownership checks (`require_role`, `require_owner`), the lock helper `lock_lead` in `domain_shared`, the error body, paging, the Makefile and the test set-up.

## 2. Endpoints in U2

| Endpoint | Caller | Result |
|---|---|---|
| `GET /api/leads` | Signed-in user | 200 page of leads (manager: all; salesperson: own); 401; 422 bad `page` |
| `POST /api/leads` | Manager | 201 lead created; 401; 403 not a manager; 422 bad field (`name`, `assignee`) |
| `GET /api/leads/{lead_id}` | Signed-in user | 200 lead with owner name; 401; 404 not found or not owned by the salesperson |
| `POST /api/leads/{lead_id}/reassign` | Manager | 200 reassigned; 401; 403 not a manager; 404 no such lead; 422 current owner, a manager, or a bad `assignee` |
| `GET /api/salespeople` | Manager | 200 owner choices for assignment; 401; 403 |

The contract's 409 on reassignment (a clash) is reached only after U3 moves Planned follow-ups; U2 never returns it. `GET /api/leads/{lead_id}/history` is read by U5.

## 3. Workflow: create a lead (US2.1, US2.2)

1. A manager opens the create form (offered to managers only, BR2.2) and enters a name and chooses one salesperson as owner.
2. The server checks sign-in (401), then role (403 for a salesperson, before any input is read, BR2.1), then each field (BR2.3, BR2.4, BR2.5).
3. IF a field is bad THEN 422 naming each bad field (`name`, `assignee`) and nothing is saved.
4. In one transaction the lead is saved with its single owner and a CREATED event is written with the manager and the time (BR2.6).
5. The server returns 201 with the lead. The owner's name is shown on the lead (BR2.7).

## 4. Workflow: reassign a lead (US2.3)

1. A manager opens a lead and chooses another salesperson.
2. The server checks sign-in (401), then role (403, BR2.8), then that the lead exists (404).
3. The server starts a transaction and locks the lead row first (BR2.11).
4. It reads the current owner. IF the target is the current owner THEN 422 naming `assignee` (BR2.9). IF the target is not an existing salesperson THEN 422 naming `assignee` (BR2.4).
5. Otherwise it stores the new owner and writes a REASSIGNED event with the previous owner, the new owner, the manager and the time (BR2.10).
6. The transaction commits and the server returns 200 with the lead.
7. A second reassignment of the same lead that arrived at the same time waits at step 3, then runs steps 4 to 6 against the new owner (AC2.3.5).
8. A refused request changes nothing and writes no event. In U2 no follow-up is touched: U3 adds the move of Planned follow-ups to step 5, inside this same transaction.

## 5. Workflow: see leads (US2.4)

1. A signed-in user opens the lead list.
2. A salesperson gets only the leads whose owner is them; a manager gets all leads (BR2.12). The list is paged by 50 and ordered by id (BR2.14).
3. A lead reassigned to a salesperson is in their list on the next request; a lead reassigned away is no longer in it.
4. A salesperson who opens another salesperson's lead gets 404 (BR2.13). A manager can open any lead.

## 6. Lead state

A lead has no status of its own in U2. Its one changing attribute is its owner, shown as the state machine below.

```mermaid
stateDiagram-v2
    [*] --> OwnedBy_A: create (manager picks salesperson A)
    OwnedBy_A --> OwnedBy_B: reassign to salesperson B (manager)
    OwnedBy_B --> OwnedBy_A: reassign to salesperson A (manager)
    OwnedBy_A --> OwnedBy_A: reassign to A (refused, 422)
```

Text fallback: a lead starts owned by the salesperson the manager picks. Only a manager changes the owner, always to a different salesperson. A reassignment to the same owner is refused with 422. Each change writes one history event.

## 7. Screens (375 px, keyboard use)

- Lead create (manager only): name field, owner choice, submit. A field error is shown beside its field.
- Lead list by role: leads with owner name; a manager sees a link to create; a salesperson does not.
- Lead detail: name, owner name, created time (Dhaka time), and for a manager the reassign control.
- Every screen works with the keyboard and at 375 px (US1.5). Bangla and English text is shown as entered.

## 8. Error handling and corners

- Wrong role on create or reassign: 403 whether the input is good or bad (AC2.2.5).
- A non-integer or unknown `assignee`: 422 naming `assignee`.
- A lead id that is not a number or does not exist: 404.
- Two managers reassign one lead together: one change is applied; the second is answered from the new state (BR2.11).
- A failure during create or reassign leaves no lead change and no event (one transaction).
- Logs never hold a password, token or personal data (US1.6).

## 9. Derived views

Entity relationship (derived from `entities.md`):

```mermaid
erDiagram
    APP_USER ||--o{ LEAD : owns
    APP_USER ||--o{ LEAD_EVENT : acts
    LEAD ||--o{ LEAD_EVENT : records
    LEAD {
        int id
        text name
        int owner_id
        timestamp created_at
    }
    LEAD_EVENT {
        int id
        int lead_id
        int actor_id
        enum event_type
        json detail
        timestamp occurred_at
    }
```

Text fallback: one user owns many leads; one lead has many events; each event has one acting user.

Rules summary (derived from `rules.md`): BR2.1 to BR2.14 as listed there.
