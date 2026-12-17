# Entities — u1-foundation

BMAD agent: Architect (Winston)

The entities this Unit creates. They come from `components.md`, `unit-of-work.md`, `requirements.md` and the SRS v1.1 Data Models. Later Units add Application, PipelineEvent, Interview, Offer, Clause and OfferClause.

```yaml
entities:
  - name: User
    owner: Accounts
    description: "A staff member who signs in: a recruiter or an interviewer. Job seekers have no account."
    attributes:
      - {name: id, type: identifier, required: true, unique: true}
      - {name: email, type: string, required: true, unique: true, constraints: "stored NFC-normalised, trimmed and lower-cased; unique without regard to case"}
      - {name: password, type: password-hash, required: true, constraints: "slow adaptive hash; never stored, logged or returned in plain text"}
      - {name: full_name, type: string, required: true, constraints: "Bangla or English"}
      - {name: role, type: enum, required: true, allowed: [recruiter, interviewer]}
      - {name: is_active, type: boolean, required: true, default: true}
    relationships:
      - {to: AuditEntry, cardinality: "one-to-many", direction: "User acts in AuditEntry"}
  - name: Job
    owner: Jobs
    description: "A job post. Its open/closed state on the public side is derived, never stored."
    attributes:
      - {name: id, type: identifier, required: true, unique: true}
      - {name: title, type: string, required: true, max: 150, constraints: "Bangla or English; shown unchanged"}
      - {name: description, type: text, required: true, max: 10000}
      - {name: department, type: string, required: true, max: 100}
      - {name: location, type: string, required: true, max: 100}
      - {name: employment_type, type: enum, required: true, allowed: [permanent, contract]}
      - {name: salary_min, type: integer, required: true, min: 0, constraints: "BDT"}
      - {name: salary_max, type: integer, required: true, min: 0, constraints: "BDT; salary_min <= salary_max"}
      - {name: openings, type: integer, required: true, min: 1}
      - {name: deadline, type: date, required: true, constraints: "Dhaka calendar date D; open until 18:00 UTC on D"}
      - {name: status, type: enum, required: true, allowed: [draft, published, closed], default: draft}
      - {name: published_at, type: instant, required: false, constraints: "UTC; empty until published; default public sort key"}
      - {name: created_at, type: instant, required: true}
      - {name: updated_at, type: instant, required: true}
    entity_constraints:
      - "openings >= 1 (database check)"
      - "salary_min <= salary_max (database check)"
      - "openings >= hired + reserved, checked under the job row lock"
    relationships:
      - {to: Application, cardinality: "one-to-many", direction: "Job receives Applications (added in u3-apply)"}
  - name: AuditEntry
    owner: Audit
    description: "Append-only record of actions other than pipeline moves."
    attributes:
      - {name: id, type: identifier, required: true, unique: true}
      - {name: actor, type: reference, references: User, required: false, constraints: "empty for automatic changes"}
      - {name: action, type: string, required: true, constraints: "for example job.published"}
      - {name: target_type, type: string, required: true}
      - {name: target_id, type: identifier, required: true}
      - {name: details, type: structured, required: true, default: "{}", constraints: "field changes only; never passwords, tokens, CV contents, names or emails"}
      - {name: created_at, type: instant, required: true}
    entity_constraints:
      - "never updated or deleted"
    relationships:
      - {to: User, cardinality: "many-to-one", direction: "AuditEntry names its actor"}
```

## Summary

| Entity | Owner | Purpose |
|---|---|---|
| User | Accounts | Staff sign-in with one of two roles |
| Job | Jobs | Job post: draft, published or closed |
| AuditEntry | Audit | Append-only record of who did what |
