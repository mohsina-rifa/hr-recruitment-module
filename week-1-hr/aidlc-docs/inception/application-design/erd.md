# Entity Relationship Diagram — Acme Digital Recruitment System

BMAD agent: Architect (Winston)

Source: `aidlc-docs/inception/requirements/srs.md` (SRS v1.0). Kept in step with the SRS; the SRS is the reference if they ever differ.

```mermaid
erDiagram
  USER {
    bigint id PK
    string email UK "unique on lower(email)"
    string password "Django hash"
    string full_name
    string role "recruiter | interviewer"
    bool is_active
  }
  JOB {
    bigint id PK
    string title
    text description
    string department
    string location
    string employment_type "permanent | contract"
    int salary_min "<= salary_max"
    int salary_max
    int openings ">= 1"
    date deadline "Dhaka date"
    string status "draft | published | closed"
    timestamptz published_at
  }
  APPLICATION {
    bigint id PK
    bigint job_id FK
    string full_name
    string email
    string email_key "UK with job_id"
    string cv_file
    string cv_type "pdf | docx"
    int cv_size "1..5242880"
    int snapshot_salary_min
    int snapshot_salary_max
    string snapshot_employment_type
    string step
    string rejected_from
    int version
  }
  PIPELINE_EVENT {
    bigint id PK
    bigint application_id FK
    string from_step
    string to_step
    text reason
    bigint actor_id FK
    timestamptz created_at
  }
  INTERVIEW {
    bigint id PK
    bigint application_id FK
    string applicant_key "no overlap per key"
    bigint interviewer_id FK "no overlap per interviewer"
    timestamptz starts_at
    timestamptz ends_at
    string status "scheduled | completed | cancelled"
    text note
    text cancel_reason
  }
  OFFER {
    bigint id PK
    bigint application_id FK "one open offer"
    int salary
    string employment_type
    bool snapshot_differs
    string status
    date expires_on "Dhaka date"
    bigint created_by_id FK
  }
  CLAUSE {
    bigint id PK
    string group "common | permanent | contract"
    string title
    text body
    int position
  }
  OFFER_CLAUSE {
    bigint id PK
    bigint offer_id FK
    bigint clause_id FK
    string title
    text body
    int position
  }
  AUDIT_ENTRY {
    bigint id PK
    bigint actor_id FK "null for automatic"
    string action
    string target_type
    bigint target_id
    jsonb details
    timestamptz created_at
  }
  JOB ||--o{ APPLICATION : receives
  APPLICATION ||--o{ PIPELINE_EVENT : "has history"
  USER ||--o{ PIPELINE_EVENT : makes
  APPLICATION ||--o{ INTERVIEW : has
  USER ||--o{ INTERVIEW : conducts
  APPLICATION ||--o{ OFFER : has
  USER ||--o{ OFFER : creates
  OFFER ||--o{ OFFER_CLAUSE : contains
  CLAUSE ||--o{ OFFER_CLAUSE : "copied into"
  USER |o--o{ AUDIT_ENTRY : acts
```

## Text Fallback

- **User** (recruiter or interviewer) — email unique ignoring case; makes pipeline events, conducts interviews, creates offers, acts in audit entries.
- **Job** — has many Applications. Checks: openings ≥ 1, salary_min ≤ salary_max.
- **Application** — belongs to one Job; unique (job_id, email_key); keeps the salary/type snapshot; has many PipelineEvents, Interviews and Offers.
- **PipelineEvent** — append-only history of moves, each made by one User.
- **Interview** — one Application, one interviewer User; no two non-cancelled interviews overlap for the same interviewer or the same applicant_key (normalised email, across all jobs).
- **Offer** — one Application; at most one open (draft, sent, accepted) offer per Application; contains OfferClauses.
- **Clause** — seeded catalogue grouped common / permanent / contract; copied into OfferClauses so later edits never change a letter.
- **AuditEntry** — append-only log of other actions; actor empty for automatic changes.

Full column types, constraints and indexes: SRS, Database Schema.
