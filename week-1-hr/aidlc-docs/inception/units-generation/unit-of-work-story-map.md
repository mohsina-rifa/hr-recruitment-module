# Unit of Work Story Map

BMAD agent: Architect (Winston)

Maps every story in `stories.md` to the Unit that builds it, following `unit-of-work.md`, `components.md` and `requirements.md`. Each story belongs to the Unit of its epic, and every Unit is a `service`.

| Story | Unit ID | Directory |
|---|---|---|
| US1.1 | U1 | u1-foundation |
| US1.2 | U1 | u1-foundation |
| US1.3 | U1 | u1-foundation |
| US1.4 | U1 | u1-foundation |
| US1.5 | U1 | u1-foundation |
| US2.1 | U2 | u2-public-jobs |
| US2.2 | U2 | u2-public-jobs |
| US2.3 | U2 | u2-public-jobs |
| US2.4 | U2 | u2-public-jobs |
| US2.5 | U2 | u2-public-jobs |
| US3.1 | U3 | u3-apply |
| US3.2 | U3 | u3-apply |
| US3.3 | U3 | u3-apply |
| US3.4 | U3 | u3-apply |
| US4.1 | U4 | u4-pipeline-screen |
| US4.2 | U4 | u4-pipeline-screen |
| US4.3 | U4 | u4-pipeline-screen |
| US4.4 | U4 | u4-pipeline-screen |
| US4.5 | U4 | u4-pipeline-screen |
| US4.6 | U4 | u4-pipeline-screen |
| US4.7 | U4 | u4-pipeline-screen |
| US4.8 | U4 | u4-pipeline-screen |
| US4.9 | U4 | u4-pipeline-screen |
| US5.1 | U5 | u5-interviews |
| US5.2 | U5 | u5-interviews |
| US5.3 | U5 | u5-interviews |
| US5.4 | U5 | u5-interviews |
| US5.5 | U5 | u5-interviews |
| US5.6 | U5 | u5-interviews |
| US6.1 | U6 | u6-offers |
| US6.2 | U6 | u6-offers |
| US6.3 | U6 | u6-offers |
| US6.4 | U6 | u6-offers |
| US6.5 | U6 | u6-offers |
| US6.6 | U6 | u6-offers |
| US6.7 | U6 | u6-offers |
| US6.8 | U6 | u6-offers |
| US6.9 | U6 | u6-offers |
| US6.10 | U6 | u6-offers |

## Cross-cutting stories

| Story | Built in | Also touches | Why |
|---|---|---|---|
| US1.1 | U1 | every Unit | Each Unit adds its own seed data, migrations, OpenAPI entries and tests to the setup U1 creates; the seed command keeps its imports inside the command (R-07) |
| US1.1, US1.4, US1.5 | U1 | U2, U6 | Named tests for AC1.1.1, AC1.4.7 and AC1.5.1 are written in U2, and AC1.1.2 in U6 |
| US1.3 | U1 | every Unit | Each Unit's staff endpoints apply the role and scope checks U1 builds |
| US2.3, US2.5 | U2 | U6 | Named tests for AC2.3.5 and AC2.5.3 are written when U6 provides hired applicants |
| US2.4 | U2 | U4 | Named test for AC2.4.5 is written when U4 provides moves |
| US3.2 | U3 | U4 | Named tests for AC3.2.2 and AC3.2.3 are written when U4 provides Rejected and Withdrawn |
| US4.1 | U4 | U5, U6 | U5 and U6 add the interviews and offers panels to the recruiter screen |
| US4.3, US4.4, US4.6 | U4 | U5, U6 | Deferred criteria AC4.3.6, AC4.4.2, AC4.6.5 and AC4.6.6 complete in U5 and U6 |
| US5.6 | U5 | U4 | Changes the pipeline's Interview → Offer rule and cancellation |
| US6.6, US6.9, US6.10 | U6 | U2, U4 | Use the job row lock and add Offer → Hired and automatic withdrawal to the pipeline |

## Implementation order within each Unit

Stories are built in their number order inside each Unit (for example US1.1 before US1.2), because each story's tests use the data the earlier ones create. For each story, the acceptance scenarios are written first, then the code, then the unit tests (team.md Testing Posture).

## Coverage verification

All 39 stories are assigned to exactly one Unit; every Unit has stories (U1 5, U2 5, U3 4, U4 9, U5 6, U6 10).
