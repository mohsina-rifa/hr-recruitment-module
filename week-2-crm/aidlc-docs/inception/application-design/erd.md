# CRM Project 2, Sales Follow-ups: Entity Relationship Diagram

BMAD agent: Architect (Winston)
Status: version 1.1, approved by the user (2026-12-18) with the clarifications on lock ordering and minute normalization (section 5, note 6).
Companion files: `architecture-diagram.md` (decisions ADR-3, ADR-4, ADR-5, ADR-6, ADR-9), `../requirements/srs.md` (section 3.9).

## 1. Diagram

```mermaid
erDiagram
    APP_USER ||--o{ LEAD : "owns (owner_id)"
    APP_USER ||--o{ FOLLOW_UP : "owns (owner_id)"
    LEAD ||--o{ FOLLOW_UP : "has"
    LEAD ||--o{ LEAD_EVENT : "history of"
    APP_USER ||--o{ LEAD_EVENT : "acted by (actor_id)"

    APP_USER {
        bigint id PK
        text email UK
        text password_hash
        text role "MANAGER or SALESPERSON"
        text full_name "Unicode"
    }
    LEAD {
        bigint id PK
        text name "Unicode"
        bigint owner_id FK "exactly one owner"
        timestamptz created_at
    }
    FOLLOW_UP {
        bigint id PK
        bigint lead_id FK
        bigint owner_id FK "lead owner while PLANNED; kept once DONE or CANCELLED"
        text kind "CALL or MEETING"
        timestamptz scheduled_at "UTC, whole minute"
        text status "PLANNED, DONE or CANCELLED"
        text note "non-empty"
        text outcome "required when DONE"
        text reason "required when CANCELLED"
        timestamptz completed_at "set when DONE or CANCELLED"
        timestamptz created_at
    }
    LEAD_EVENT {
        bigint id PK
        bigint lead_id FK
        bigint actor_id FK
        text event_type "CREATED, PLANNED, RESCHEDULED, DONE, CANCELLED, REASSIGNED"
        jsonb detail "old and new values, text, owners"
        timestamptz occurred_at "UTC"
    }
```

## 2. Text fallback

Entities and their attributes:

- **app_user**: id (primary key), email (unique), password_hash, role (MANAGER or SALESPERSON), full_name (Unicode text).
- **lead**: id (primary key), name (Unicode text), owner_id (references app_user; exactly one owner), created_at (UTC).
- **follow_up**: id (primary key), lead_id (references lead), owner_id (references app_user; the lead's owner while Planned; kept unchanged once Done or Cancelled), kind (CALL or MEETING), scheduled_at (UTC timestamp on a whole minute), status (PLANNED, DONE or CANCELLED), note (non-empty), outcome (required when DONE), reason (required when CANCELLED), completed_at (set when DONE or CANCELLED), created_at (UTC).
- **lead_event**: id (primary key), lead_id (references lead), actor_id (references app_user, the acting user), event_type (CREATED, PLANNED, RESCHEDULED, DONE, CANCELLED or REASSIGNED), detail (JSON: old and new Dhaka date and time, outcome, reason, from owner and to owner, as the event needs), occurred_at (UTC).

Relationships:

- One app_user owns many leads (one owner per lead).
- One app_user owns many follow-ups through owner_id.
- One lead has many follow-ups.
- One lead has many lead_events (history).
- One app_user acts in many lead_events (actor_id).

## 3. Constraints and rules held by the database

| Rule | Where | Requirement |
|---|---|---|
| Exactly one owner per lead | lead.owner_id not null | FR1.1, A2 |
| One clash per owner, date and minute while Planned | Partial unique index on follow_up (owner_id, scheduled_at) WHERE status = 'PLANNED' | FR2.3, NFR1 |
| A Planned follow-up has the lead's owner as owner_id | Reassignment updates lead.owner_id and the owner_id of its Planned follow-ups in one transaction; Done and Cancelled rows keep their original owner_id | FR5.3, FR5.4, FR5.5 |
| Start time on a whole minute | CHECK (date_trunc('minute', scheduled_at) = scheduled_at) | FR2.2, A5 |
| Outcome required when Done | CHECK (status != 'DONE' OR length(trim(outcome)) > 0) | FR3.1 |
| Reason required when Cancelled | CHECK (status != 'CANCELLED' OR length(trim(reason)) > 0) | FR3.2 |
| Note required | CHECK (length(trim(note)) > 0) | FR2.1 |
| Terminal follow-ups are locked | BEFORE UPDATE trigger on follow_up: refuse when old status is DONE or CANCELLED | FR3.3, FR5.5 |
| History is append-only | BEFORE UPDATE and BEFORE DELETE triggers on lead_event: refuse | FR8.2 |
| Event types are fixed | CHECK on event_type | FR8.1 |

## 4. Indexes

| Index | Purpose |
|---|---|
| Partial unique (owner_id, scheduled_at) WHERE status = 'PLANNED' | Clash guarantee (FR2.3, FR5.4) |
| (owner_id, status, scheduled_at) | Worklist views: Overdue, Today, Upcoming (FR4) |
| (owner_id, status, completed_at) | Weekly Done counts (FR7.2) |
| (lead_id, occurred_at, id) | Lead history in order (FR8.1) |
| (lead_id) on follow_up | Follow-ups of a lead |

## 5. Notes

- The partial unique index is on owner_id and scheduled_at, because the Dhaka date and start minute map 1:1 to the UTC minute (A4, ADR-6). A planned follow-up of a lead is always owned by that lead's owner, so the index covers the rule for the lead owner's schedule (FR2.3, whichever user makes the request).
- Done and Cancelled rows keep their original owner_id (FR5.5). Only Planned rows move in a reassignment.
- No duration is stored; a follow-up has a start minute only (A5).
- completed_at is the timestamp of the Done or Cancelled action; the weekly window uses it (FR7.2).
- Text columns hold Unicode; the database encoding is UTF-8 (NFR8).
- No table for a lead note exists; lead notes are out of scope.
- Lock ordering (clarification, 2026-12-18): scheduling, rescheduling and reassignment lock the `lead` row first, then the affected `follow_up` rows in ascending `id` order, then write. The partial unique index is the final guarantee. Full rule: SRS section 3.9 and architecture ADR-9.
- Minute normalization (clarification, 2026-12-18): a requested time is truncated to the whole minute in Dhaka time before any check. Only whole-minute values reach `scheduled_at`, which the CHECK constraint enforces; the index compares the same values the checks compare.
