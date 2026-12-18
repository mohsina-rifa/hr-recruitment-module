# Entities — u2-public-jobs

BMAD agent: Architect (Winston)

U2 adds no stored entity. It uses U1's `Job` and `AuditEntry` (see u1-foundation `entities.md`) and adds two derived, never-stored views: the job's open state and the public search. Sources: `unit-of-work.md` (U2), `stories.md` (US2.1–US2.5), `requirements.md` (FR1.2–FR1.7, FR2.1–FR2.7), `components.md` (Jobs), `contract-summary.md` and the SRS v1.1 Job model.

```yaml
entities:
  - name: Job
    owner: Jobs
    description: "Defined in u1-foundation. U2 sets status to closed (close now) and back to published (reopen), and may change deadline and openings on reopen."
    attributes:
      - {name: status, type: enum, required: true, allowed: [draft, published, closed], constraints: "U2 adds published -> closed (close now) and closed or past-deadline published -> published (reopen)"}
      - {name: deadline, type: date, required: true, constraints: "reopen sets a new Dhaka date >= today in Dhaka"}
      - {name: openings, type: integer, required: true, min: 1, constraints: "optional on reopen; never below hired + reserved, checked under the job row lock"}
    relationships:
      - {to: AuditEntry, cardinality: "one-to-many", direction: "Job is the target of job.published, job.closed and job.reopened entries"}
  - name: JobOpenState
    owner: Jobs
    description: "Derived on every read and every apply; never stored, so no background job is needed."
    attributes:
      - {name: is_open, type: boolean, required: true, constraints: "status = published AND now < 18:00 UTC on deadline D AND hired < openings"}
      - {name: closed_reason, type: enum, required: false, allowed: [deadline_passed, closed_by_recruiter, full], constraints: "empty when open; full only when hired >= openings"}
  - name: PublicJobSearch
    owner: Jobs
    description: "The public search request; every field lives in the URL query string."
    attributes:
      - {name: q, type: string, required: false, max: 100, constraints: "plain text; NFC-normalised; matched case-insensitively within title or description"}
      - {name: department, type: string, required: false, constraints: "exact match ignoring case; offered from the departments open jobs have"}
      - {name: location, type: string, required: false, constraints: "exact match ignoring case; offered from the locations open jobs have"}
      - {name: employment_type, type: enum, required: false, allowed: [permanent, contract]}
      - {name: salary_min, type: integer, required: false, min: 0, constraints: "BDT; alone is allowed"}
      - {name: salary_max, type: integer, required: false, min: 0, constraints: "BDT; alone is allowed; salary_min <= salary_max when both given"}
      - {name: ordering, type: enum, required: false, allowed: [-published_at], default: "-published_at"}
      - {name: page, type: integer, required: false, min: 1, default: 1}
      - {name: page_size, type: integer, required: false, min: 1, max: 100, default: 20}
    entity_constraints:
      - "salary_min <= salary_max when both are given"
```

## Summary

| Entity | Kind | Purpose |
|---|---|---|
| Job | stored (U1) | U2 adds close, reopen and the public read |
| JobOpenState | derived | Whether a job takes applications now, and why not |
| PublicJobSearch | request | The URL-held search, filters, sort and page |
