# Entities: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `components.md` (FollowUps), `contract-summary.md` (C3, C7, C8, C10, schema FollowUp), `requirements.md` (FR2.1 to FR2.3, FR3.1 to FR3.4, A3 to A5, NFR4).
Scope: U3 owns one entity, FollowUp (component FollowUps). It writes history through the U2 History service and reads Lead and AppUser by key.

## Source of truth

```yaml
entities:
  - name: FollowUp
    owned_by: FollowUps
    description: A Call or Meeting planned on a lead. Starts Planned; ends Done or Cancelled.
    identifier: id
    attributes:
      - name: id
        logical_type: integer
        required: true
        unique: true
        note: Surrogate key; ties ordering for locks (ascending id) and the history order.
      - name: lead_id
        logical_type: integer
        required: true
        references: Lead.id
        note: Held as a key; the lead row is locked by id without a call to Leads.
      - name: owner_id
        logical_type: integer
        required: true
        references: AppUser.id
        constraints: the salesperson who owns the lead when the follow-up is planned, or the owner after a move (FR5.4); Done and Cancelled keep their owner (FR5.5)
      - name: kind
        logical_type: enum
        required: true
        allowed_values: [CALL, MEETING]
        note: Both kinds have the same rules (A3).
      - name: status
        logical_type: enum
        required: true
        allowed_values: [PLANNED, DONE, CANCELLED]
        defaults: PLANNED
        note: Done and Cancelled are terminal (FR3.3).
      - name: scheduled_at
        logical_type: timestamp
        required: true
        constraints: stored in UTC, whole minute (seconds set to zero); the Dhaka date and minute are derived from it
        note: The clash key is (owner_id, Dhaka date, Dhaka minute) for Planned rows.
      - name: note
        logical_type: text
        required: true
        constraints: non-empty after trimming; maximum 1000 characters
      - name: outcome
        logical_type: text
        required: false
        constraints: required and non-empty when status becomes DONE; maximum 1000 characters; locked afterwards
      - name: reason
        logical_type: text
        required: false
        constraints: required and non-empty when status becomes CANCELLED; maximum 1000 characters; locked afterwards
      - name: completed_at
        logical_type: timestamp
        required: false
        note: Set when the status becomes DONE or CANCELLED (AC3.4.3); technical column in UTC.
      - name: created_at
        logical_type: timestamp
        required: true
        defaults: current time, stored in UTC
        note: Technical column.
    entity_constraints:
      - At most one PLANNED follow-up per (owner_id, Dhaka date, Dhaka minute); enforced by a partial unique index (NFR1).
      - A DONE or CANCELLED follow-up never changes status, scheduled_at, note, outcome, reason or owner_id (FR3.3, FR5.5); enforced by a database trigger (AC3.6.4).
    relationships:
      - target: Lead
        cardinality: many FollowUps to one Lead
        direction: FollowUp to Lead
      - target: AppUser
        cardinality: many FollowUps to one AppUser (owner)
        direction: FollowUp to AppUser
```

## Summary

U3 adds one table, `follow_up`, to the shared schema (contract C10), with the partial unique index and the lock trigger. No element is added that nothing upstream asks for. `completed_at` is required by AC3.4.3, `created_at` and `id` are technical columns that the entity needs.
