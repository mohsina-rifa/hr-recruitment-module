# Domain Design — Components

BMAD agent: Architect (Winston)

Derived from the approved SRS v1.1 (Components, Data Models, Core Workflows), `requirements.md` (FR1–FR8) and `stories.md` (US1.1–US6.10). No new design: this records the approved building blocks in AI-DLC's catalogue form. Deployment grouping (one Django monolith) is confirmed in Units Generation.

## Component Catalogue

```yaml
components:
  - name: Core
    summary: "Shared time, error, paging and seed functions with no business rules"
    behaviour: "Single clock now_utc(); Dhaka/UTC conversion and the deadline cutoff (00:00 Dhaka on D+1 = 18:00 UTC on D); one error body (422 naming fields, 401/403/404/409, named constraint violations to 409, deadlock to 409 try_again); paging with a maximum page size of 100; idempotent non-destructive seed command; health check."
    responsibilities:
      - "Time and Dhaka-date functions"
      - "Error mapping"
      - "Paging"
      - "Seed data"
      - "Health endpoint"
    depends_on: []
    dependents:
      - component: Accounts
        interaction: "time, errors"
      - component: Jobs
        interaction: "time, paging, errors"
      - component: Applications
        interaction: "time, errors, paging"
      - component: Interviews
        interaction: "time, errors, paging"
      - component: Offers
        interaction: "time, errors, paging"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "health check"
    entities: []
  - name: Audit
    summary: "Append-only audit log of actions other than pipeline moves"
    behaviour: "record(actor, action, target, details) appends one entry; entries are never updated or deleted; details hold field changes only and never passwords, tokens, CV contents, names or emails."
    responsibilities:
      - "Audit entries"
    depends_on:
      - component: Accounts
        interaction: "actor user reference"
        style: sync
    dependents:
      - component: Jobs
        interaction: "publish, close and reopen entries"
      - component: Applications
        interaction: "automatic side effects"
      - component: Interviews
        interaction: "schedule, reschedule, cancel, complete entries"
      - component: Offers
        interaction: "create, send, respond, withdraw entries"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "audit storage"
    entities:
      - name: AuditEntry
        identifier: id
        attributes: [actor, action, target_type, target_id, details, created_at]
        references:
          - entity: User
            owned_by: Accounts
            relationship: "each entry names the user who acted, or none for automatic changes"
  - name: Accounts
    summary: "Staff sign-in, roles and permission checks"
    behaviour: "Recruiters and interviewers sign in with email and password; passwords hashed with Django's default hasher; session authentication with CSRF on every write, including the anonymous login; unauthenticated calls answer 401 and the wrong role 403; staff records are reached only through querysets scoped to the caller, so others' records answer 404."
    responsibilities:
      - "Users and roles"
      - "Sign-in and sign-out"
      - "Role permissions"
      - "Interviewer list for scheduling"
    depends_on:
      - component: Core
        interaction: "time, errors"
        style: sync
    dependents:
      - component: Audit
        interaction: "actor user reference"
      - component: Applications
        interaction: "recruiter who moved the applicant"
      - component: Interviews
        interaction: "interviewer must have the interviewer role"
      - component: Offers
        interaction: "recruiter who created the offer"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "users and sessions"
    entities:
      - name: User
        identifier: id
        attributes: [email, password, full_name, role, is_active]
  - name: Jobs
    summary: "Job posts, publishing, closing, reopening and public search"
    behaviour: "Draft → Published → Closed; publishing or changing a deadline needs a Dhaka date of today or later; a job is open while published, before 18:00 UTC on its deadline date and while hired < openings, evaluated on every read and apply; reopen only with openings left and a future deadline; openings may never be set below hired plus reserved, under the job row lock; public search by keyword (plain text, Bangla and English, case-insensitive), department, location, type and overlapping salary range, paged, with filters in the URL."
    responsibilities:
      - "Job lifecycle"
      - "Is-open rule"
      - "Opening-limit lock"
      - "Public job list and page"
    depends_on:
      - component: Applications
        interaction: "hired count for the opening limit"
        style: sync
      - component: Offers
        interaction: "reserved count for the opening limit"
        style: sync
      - component: Audit
        interaction: "publish, close and reopen entries"
        style: sync
      - component: Core
        interaction: "time, paging, errors"
        style: sync
    dependents:
      - component: Applications
        interaction: "is the job open; job row lock"
      - component: Offers
        interaction: "job row lock and openings"
      - component: RecruiterScreen
        interaction: "jobs panel"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "jobs and the job row lock"
    entities:
      - name: Job
        identifier: id
        attributes: [title, description, department, location, employment_type, salary_min, salary_max, openings, deadline, status, published_at]
  - name: Applications
    summary: "Applying with a real CV, and the applicant pipeline"
    behaviour: "One application per job per normalised email (trimmed, lower-cased), also after Rejected or Withdrawn; CV must parse as a real PDF or DOCX of 1 byte to 5 MB and is stored privately under a generated name, deleted if the transaction fails; the application keeps a snapshot of salary range and type; pipeline moves follow allowed_moves (forward one, back one with reason, any active step to Rejected, Withdrawn with reason and final, undo rejection to rejected_from with reason, Hired final); Interview → Offer needs a completed interview, Offer → Hired an Accepted offer; a stale version answers 409; leaving Interview cancels Scheduled interviews and Rejected, Withdrawn or Offer → Interview withdraws the open offer, in the same transaction; every move is recorded and never edited."
    responsibilities:
      - "Apply and CV validation"
      - "Duplicate prevention"
      - "Pipeline moves and history"
      - "CV download for recruiters"
    depends_on:
      - component: Jobs
        interaction: "is the job open; job row lock"
        style: sync
      - component: Interviews
        interaction: "cancel Scheduled interviews; has a completed interview"
        style: sync
      - component: Offers
        interaction: "withdraw open offer; has an Accepted offer"
        style: sync
      - component: Audit
        interaction: "automatic side effects"
        style: sync
      - component: Accounts
        interaction: "recruiter who moved the applicant"
        style: sync
      - component: Core
        interaction: "time, errors, paging"
        style: sync
    dependents:
      - component: Jobs
        interaction: "hired count for the opening limit"
      - component: Interviews
        interaction: "application must be at step Interview"
      - component: Offers
        interaction: "step must be Offer; snapshot"
      - component: RecruiterScreen
        interaction: "applicants panel"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "applications, unique (job, email_key), row locks"
      - name: Private file storage
        kind: object-store
        purpose: "CV files outside the web root"
    entities:
      - name: Application
        identifier: id
        attributes: [full_name, email, email_key, cv_file, cv_type, cv_size, snapshot_salary_min, snapshot_salary_max, snapshot_employment_type, step, rejected_from, version]
        references:
          - entity: Job
            owned_by: Jobs
            relationship: "each application belongs to one job"
      - name: PipelineEvent
        identifier: id
        attributes: [from_step, to_step, reason, created_at]
        references:
          - entity: Application
            owned_by: Applications
            relationship: "each move belongs to one application"
          - entity: User
            owned_by: Accounts
            relationship: "each move is made by one recruiter"
  - name: Interviews
    summary: "Clash-free interview scheduling and interviewer completion"
    behaviour: "Schedule for an application at step Interview with one interviewer, Dhaka input stored in UTC, end after start; no overlap for the same interviewer or the same normalised applicant email across all jobs (half-open, cancelled ignored), enforced by database exclusion constraints; nothing touching Friday or Saturday in Dhaka; only recruiters reschedule or cancel (reason optional); rescheduling repeats every check and keeps the old times on failure; interviewers see only their own and complete one with a note at or after its end."
    responsibilities:
      - "Schedule, reschedule, cancel"
      - "Clash and weekend checks"
      - "My interviews and completion"
    depends_on:
      - component: Applications
        interaction: "application must be at step Interview"
        style: sync
      - component: Accounts
        interaction: "interviewer must have the interviewer role"
        style: sync
      - component: Audit
        interaction: "schedule, reschedule, cancel, complete entries"
        style: sync
      - component: Core
        interaction: "time, errors, paging"
        style: sync
    dependents:
      - component: Applications
        interaction: "cancel Scheduled interviews; has a completed interview"
      - component: RecruiterScreen
        interaction: "interviews panel"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "interviews and exclusion constraints (btree_gist)"
    entities:
      - name: Interview
        identifier: id
        attributes: [applicant_key, starts_at, ends_at, status, note, cancel_reason]
        references:
          - entity: Application
            owned_by: Applications
            relationship: "each interview is for one application"
          - entity: User
            owned_by: Accounts
            relationship: "each interview has one interviewer"
  - name: Offers
    summary: "Offer letters from clauses within the opening limit"
    behaviour: "Create for an application at step Offer, taking the job's current salary and type with common clauses plus that type's clauses (copied into the offer); warn when terms differ from the snapshot; Draft → Sent → Accepted / Declined / Expired / Withdrawn; cannot send with a past expiry; Sent offers expire at 00:00 Dhaka after their expiry date; Accepted offers do not expire; Sent and Accepted offers reserve an opening and hired plus reserved never exceeds openings, checked under the job row lock; one open offer per application; printable letter in Bangla and English."
    responsibilities:
      - "Clause catalogue"
      - "Offer lifecycle and expiry"
      - "Opening limit"
      - "Printable letter"
    depends_on:
      - component: Jobs
        interaction: "job row lock and openings"
        style: sync
      - component: Applications
        interaction: "step must be Offer; snapshot"
        style: sync
      - component: Audit
        interaction: "create, send, respond, withdraw entries"
        style: sync
      - component: Accounts
        interaction: "recruiter who created the offer"
        style: sync
      - component: Core
        interaction: "time, errors, paging"
        style: sync
    dependents:
      - component: Jobs
        interaction: "reserved count for the opening limit"
      - component: Applications
        interaction: "withdraw open offer; has an Accepted offer"
      - component: RecruiterScreen
        interaction: "offers panel"
    external_dependencies:
      - name: PostgreSQL
        kind: database
        purpose: "offers, one-open-offer index, row locks"
    entities:
      - name: Offer
        identifier: id
        attributes: [salary, employment_type, snapshot_differs, status, expires_on, sent_at, responded_at, withdrawn_at]
        references:
          - entity: Application
            owned_by: Applications
            relationship: "each offer is for one application"
          - entity: User
            owned_by: Accounts
            relationship: "each offer is created by one recruiter"
      - name: Clause
        identifier: id
        attributes: [group, title, body, position]
      - name: OfferClause
        identifier: id
        attributes: [title, body, position]
        references:
          - entity: Offer
            owned_by: Offers
            relationship: "each copied clause belongs to one offer"
  - name: RecruiterScreen
    summary: "The one recruiter screen with its panels"
    behaviour: "Renders the applicants, jobs, interviews and offers panels from the other components' services; holds no business rules; panel and filters live in the URL; every write goes through the API."
    responsibilities:
      - "Recruiter screen pages"
    depends_on:
      - component: Jobs
        interaction: "jobs panel"
        style: sync
      - component: Applications
        interaction: "applicants panel"
        style: sync
      - component: Interviews
        interaction: "interviews panel"
        style: sync
      - component: Offers
        interaction: "offers panel"
        style: sync
    dependents: []
    external_dependencies: []
    entities: []
```

## Component Diagram

```mermaid
graph LR
  Audit -->|actor| Accounts
  Accounts -->|time| Core
  Jobs -->|hired count| Applications
  Jobs -->|reserved count| Offers
  Jobs -->|audit| Audit
  Jobs -->|time| Core
  Applications -->|job open, lock| Jobs
  Applications -->|cancel interviews| Interviews
  Applications -->|withdraw offer| Offers
  Applications -->|audit| Audit
  Applications -->|recruiter| Accounts
  Applications -->|time| Core
  Interviews -->|step check| Applications
  Interviews -->|interviewer| Accounts
  Interviews -->|audit| Audit
  Interviews -->|time| Core
  Offers -->|lock, openings| Jobs
  Offers -->|step check| Applications
  Offers -->|audit| Audit
  Offers -->|recruiter| Accounts
  Offers -->|time| Core
  RecruiterScreen -->|jobs panel| Jobs
  RecruiterScreen -->|applicants panel| Applications
  RecruiterScreen -->|interviews panel| Interviews
  RecruiterScreen -->|offers panel| Offers
```

Text fallback: Core depends on nothing; Audit depends on Accounts; Accounts depends on Core; Jobs depends on Applications, Offers, Audit, Core; Applications depends on Jobs, Interviews, Offers, Audit, Accounts, Core; Interviews depends on Applications, Accounts, Audit, Core; Offers depends on Jobs, Applications, Audit, Accounts, Core; RecruiterScreen depends on Jobs, Applications, Interviews, Offers.

## Component Summary

| Component | Purpose | Depends On | Dependents | Entities Owned |
|---|---|---|---|---|
| Core | Shared time, error, paging and seed functions with no business rules | — | Accounts, Jobs, Applications, Interviews, Offers | — |
| Audit | Append-only audit log of actions other than pipeline moves | Accounts | Jobs, Applications, Interviews, Offers | AuditEntry |
| Accounts | Staff sign-in, roles and permission checks | Core | Audit, Applications, Interviews, Offers | User |
| Jobs | Job posts, publishing, closing, reopening and public search | Applications, Offers, Audit, Core | Applications, Offers, RecruiterScreen | Job |
| Applications | Applying with a real CV, and the applicant pipeline | Jobs, Interviews, Offers, Audit, Accounts, Core | Jobs, Interviews, Offers, RecruiterScreen | Application, PipelineEvent |
| Interviews | Clash-free interview scheduling and interviewer completion | Applications, Accounts, Audit, Core | Applications, RecruiterScreen | Interview |
| Offers | Offer letters from clauses within the opening limit | Jobs, Applications, Audit, Accounts, Core | Jobs, Applications, RecruiterScreen | Offer, Clause, OfferClause |
| RecruiterScreen | The one recruiter screen with its panels | Jobs, Applications, Interviews, Offers | — | — |

## Entity Ownership

| Entity | Owning Component | Identifier | Attributes | References |
|---|---|---|---|---|
| AuditEntry | Audit | id | actor, action, target_type, target_id, details, created_at | User (Accounts) |
| User | Accounts | id | email, password, full_name, role, is_active | — |
| Job | Jobs | id | title, description, department, location, employment_type, salary_min, salary_max, openings, deadline, status, published_at | — |
| Application | Applications | id | full_name, email, email_key, cv_file, cv_type, cv_size, snapshot_salary_min, snapshot_salary_max, snapshot_employment_type, step, rejected_from, version | Job (Jobs) |
| PipelineEvent | Applications | id | from_step, to_step, reason, created_at | Application (Applications), User (Accounts) |
| Interview | Interviews | id | applicant_key, starts_at, ends_at, status, note, cancel_reason | Application (Applications), User (Accounts) |
| Offer | Offers | id | salary, employment_type, snapshot_differs, status, expires_on, sent_at, responded_at, withdrawn_at | Application (Applications), User (Accounts) |
| Clause | Offers | id | group, title, body, position | — |
| OfferClause | Offers | id | title, body, position | Offer (Offers) |

## External Dependencies

| Component | Dependency | Kind | Purpose |
|---|---|---|---|
| Core | PostgreSQL | database | health check |
| Audit | PostgreSQL | database | audit storage |
| Accounts | PostgreSQL | database | users and sessions |
| Jobs | PostgreSQL | database | jobs and the job row lock |
| Applications | PostgreSQL | database | applications, unique (job, email_key), row locks |
| Applications | Private file storage | object-store | CV files outside the web root |
| Interviews | PostgreSQL | database | interviews and exclusion constraints (btree_gist) |
| Offers | PostgreSQL | database | offers, one-open-offer index, row locks |

## Rationale

| Component | Why a separate building block |
|---|---|
| Core | Shared mechanics with no business rules, used by every area; keeps time and error handling in one tested place |
| Audit | Append-only, different lifecycle and access pattern from the records it describes |
| Accounts | Distinct concern (identity and permissions) used by every staff action |
| Jobs | Owns the job lifecycle and the opening-limit lock other areas rely on |
| Applications | Owns the applicant and the pipeline, the system's central state machine |
| Interviews | Distinct rules (clashes, weekends) and a distinct user (interviewer) |
| Offers | Distinct lifecycle, clause catalogue and capacity rule |
| RecruiterScreen | Presentation only; changes at a different rate from the rules |

**Deliberate cycles:** Applications ↔ Interviews, Applications ↔ Offers, Jobs ↔ Applications and Jobs ↔ Offers depend on each other. A move must cancel interviews or withdraw offers in the same transaction; scheduling or creating an offer must check the applicant's step; and the opening limit in Jobs must count hired applicants and reserved offers under the job row lock. These are cycles between business areas, not between Python modules (ADR-002):

- Each area exposes a small read-only `selectors` module (for example `hired_count(job_id)`, `reserved_count(job_id, now)`) and a `services` module for writes.
- Cross-area calls import the other area's `selectors` or `services` inside the calling function, never at module top level.
- Model foreign keys use lazy string references (`"applications.Application"`, `settings.AUTH_USER_MODEL`), so no `models` module imports another area's models.
- `selectors` modules import only their own area's models, so loading any module never pulls in a module that imports it back.
- A test imports every area module on its own to prove there is no import cycle.

**Accounts references:** Audit, Applications, Interviews and Offers depend on Accounts only through a foreign key to the user model (`settings.AUTH_USER_MODEL`) and, for Interviews, the interviewer role check. Accounts depends on none of them, so these edges add no cycle.

**Accepted as is (R-05):** Core owns the seed command as a composition root. Seeding loads data through each owning area's own services or factories, imported inside the command, so Core holds no business rules and the rules it loads stay with their owners. A seed command is an entry point like a view, not part of Core's runtime dependencies, so it is not listed as a dependency.

**Accepted as is (R-06):** `traceability.json` maps each story to the component that answers its main request (for example US1.1 to Core, which owns the project setup). Secondary components and entities are traced through the acceptance criteria and the QA checkpoints (`qa-checkpoints.md`), and Units Generation maps every story to its unit, so adding secondary targets here would repeat that mapping.

**Alternatives Rejected:** splitting by layer (one models app, one services app), rejected because each requirement group would be spread across every layer; merging Interviews and Offers into Applications, rejected because it would make one very large component with three state machines.
