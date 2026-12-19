# Entities: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `components.md` (Leads, History), `contract-summary.md` (C2, C8, C10, schemas Lead, LeadIn, HistoryEvent), `requirements.md` (FR1.1, FR5.3, FR8.1, A2, NFR1, NFR7).
Scope: U2 owns two entities: Lead (component Leads) and LeadEvent (component History). AppUser belongs to U1 and is referenced only by key.

## Source of truth

```yaml
entities:
  - name: Lead
    owned_by: Leads
    description: A sales lead of Acme Tees. Has exactly one owner, a salesperson.
    identifier: id
    attributes:
      - name: id
        logical_type: integer
        required: true
        unique: true
        note: Surrogate key; the stable list order for leads (NFR7).
      - name: name
        logical_type: text
        required: true
        constraints: non-empty after trimming; maximum 200 characters; Bangla or English, stored as entered (LeadIn.name)
      - name: owner_id
        logical_type: integer
        required: true
        references: AppUser.id
        constraints: exactly one owner at any time (A2, AC2.1.2); the user must hold the SALESPERSON role (AC2.3.4)
        note: Input field is named assignee in the API (AC2.1.3 names assignee).
      - name: created_at
        logical_type: timestamp
        required: true
        defaults: current time, stored in UTC
        note: Technical column. Shown in Dhaka time (NFR9).
    entity_constraints:
      - A lead has exactly one owner; there is no second-owner field (AC2.1.2).
      - The owner is a salesperson; a manager is refused as owner (AC2.3.4).
    relationships:
      - target: AppUser
        cardinality: many Leads to one AppUser (owner)
        direction: Lead to AppUser
        note: Held as a key; the screen shows the owner's name (AC2.1.5).
      - target: LeadEvent
        cardinality: one Lead to many LeadEvents
        direction: LeadEvent to Lead
  - name: LeadEvent
    owned_by: History
    description: One entry of a lead's history. Written inside the transaction of the change it records.
    identifier: id
    attributes:
      - name: id
        logical_type: integer
        required: true
        unique: true
        note: Surrogate key; breaks ties in the history order (occurred_at, id).
      - name: lead_id
        logical_type: integer
        required: true
        references: Lead.id
        note: Held as a key only; History does not call Leads.
      - name: actor_id
        logical_type: integer
        required: true
        references: AppUser.id
        note: The acting user (FR8.1).
      - name: event_type
        logical_type: enum
        required: true
        allowed_values: [CREATED, PLANNED, RESCHEDULED, DONE, CANCELLED, REASSIGNED]
        note: U2 writes CREATED and REASSIGNED. The other four are written by U3 through the same write service.
      - name: detail
        logical_type: structured
        required: true
        defaults: empty
        note: Event data. REASSIGNED holds from (previous owner) and to (new owner). CREATED holds the owner.
      - name: occurred_at
        logical_type: timestamp
        required: true
        defaults: current time, stored in UTC
        note: Technical column shown in Dhaka time.
    entity_constraints:
      - An event is never updated or deleted. The application only inserts in U2; the database rule that refuses update and delete is built in U5 (FR8.2).
    relationships:
      - target: Lead
        cardinality: many LeadEvents to one Lead
        direction: LeadEvent to Lead
      - target: AppUser
        cardinality: many LeadEvents to one AppUser (actor)
        direction: LeadEvent to AppUser
```

## Summary

U2 adds two tables to the shared schema (contract C10): `lead` (id, name, owner_id, created_at) and `lead_event` (id, lead_id, actor_id, event_type, detail, occurred_at). Both come from the approved component catalogue and the Lead and HistoryEvent schemas of the contract; no element is added that nothing upstream asks for. `id` and the two timestamps are technical columns that the elements above need.
