# Performance Design — u1-foundation

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

| Requirement | Design |
|---|---|
| NFR9.1 | No benchmark, so no caching tier; queries select only needed rows and use indexes on `status`, `published_at` and `deadline` (from the SRS Database Schema) |
| NFR8.1 | One shared paginator in `core`: default 20, maximum 100, invalid values raise `Invalid(page_size)` → 422; every list endpoint uses it |
