# Scalability Requirements — u1-foundation

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U1's `functional-spec.md`, `rules.md` and `entities.md`, `contract-summary.md` and the approved SRS v1.1. No target is invented: NFR9 (performance) is withdrawn by an approved decision.

| ID | Requirement | Target |
|---|---|---|
| NFR7.1 | Publish and openings edits take the job row lock first (lock order job → application → interview/offer) | Simultaneous publish or edit of one job stays correct |
| NFR7.2 | Each transaction sets lock_timeout 5 s; a deadlock or timeout rolls back fully and answers 409 `try_again`; no automatic retry | Named concurrency test in U1: two simultaneous openings edits or publishes of one job, and a forced lock timeout answering 409 `try_again` |
| NFR8.2 | Every staff list is paged (maximum 100) | AC1.4.14, AC1.4.15 |

**Load projection:** one company's recruiting team on one local machine; no scaling target is set (local only, team.md Deployment).
