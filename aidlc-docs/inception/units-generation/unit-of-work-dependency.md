# Unit of Work Dependencies

BMAD agent: Architect (Winston)

Topology only; Delivery Planning chooses the build sequence. Derived from `unit-of-work.md`, `components.md`, `decisions.md`, `requirements.md` and the Deferred Test Dependencies in `stories.md`.

## Dependency DAG

```mermaid
graph RL
  U2[u2-public-jobs] --> U1[u1-foundation]
  U3[u3-apply] --> U2
  U4[u4-pipeline-screen] --> U3
  U5[u5-interviews] --> U4
  U6[u6-offers] --> U5
```

Text fallback: u2-public-jobs depends on u1-foundation; u3-apply depends on u2-public-jobs; u4-pipeline-screen depends on u3-apply; u5-interviews depends on u4-pipeline-screen; u6-offers depends on u5-interviews. The graph is a chain with no cycles.

## Why each edge exists

| Unit | Depends on | Reason |
|---|---|---|
| u2-public-jobs | u1-foundation | Needs the project, Core time and paging, published jobs and audit |
| u3-apply | u2-public-jobs | Applying needs the is-open rule and an open public job |
| u4-pipeline-screen | u3-apply | Moves need applications to exist |
| u5-interviews | u4-pipeline-screen | Scheduling needs an applicant moved to Interview |
| u6-offers | u5-interviews | An applicant reaches Offer only after a completed interview (AC4.4.2, US5.6) |

## Integration points

| Between | Mechanism |
|---|---|
| All Units | One Django project and one PostgreSQL database; in-process `services` and `selectors` calls with function-level imports (ADR-002) |
| u1, u4, u6 | Jobs reads `hired_count` and `reserved_count` under the job row lock (ADR-006). U1 adds both returning 0; u4 replaces `hired_count` and u6 replaces `reserved_count` with real counts, each tested in that Unit |
| u4 ↔ u5, u6 | Pipeline moves cancel interviews and withdraw offers in the same transaction (ADR-002) |
| u1 ↔ all | The seed command loads each Unit's seed data through its own services, imported inside the command (R-07) |

## Parallel development opportunities

None: every Unit needs the data the previous one creates, so the only valid topological order is the chain. This matches the person's choice to build Units one by one.

## Forward test dependencies

Thirteen criteria of earlier Units need data that later Units create (Deferred Test Dependencies in `stories.md`; Deferred Criteria Closure in `qa-checkpoints.md`). They are not edges: an earlier Unit's code and its other tests pass without the later Unit, and each deferred criterion has an interim test there. The later Unit writes the named test when it is built, and it is already downstream in the chain, so the DAG stays acyclic.

## Edge block

```yaml
units:
  - name: u1-foundation
    kind: service
    depends_on: []
  - name: u2-public-jobs
    kind: service
    depends_on: [u1-foundation]
  - name: u3-apply
    kind: service
    depends_on: [u2-public-jobs]
  - name: u4-pipeline-screen
    kind: service
    depends_on: [u3-apply]
  - name: u5-interviews
    kind: service
    depends_on: [u4-pipeline-screen]
  - name: u6-offers
    kind: service
    depends_on: [u5-interviews]
```
