# Domain Design — Questions

BMAD agent: Architect (Winston)

The component boundaries, entity ownership and interactions were already decided and approved in the SRS v1.1 Components and Data Models sections. Each question below records that approved answer instead of asking it again.

### Question 1: Component boundaries
How should the system be split into building blocks?

A. By business area (Accounts, Jobs, Applications, Interviews, Offers, Audit, Core, RecruiterScreen)
B. By technical layer
X. Other (please specify)

[Answer]: A — approved in SRS v1.1, Components

### Question 2: Entity ownership
Who owns the pipeline history and the clause catalogue?

A. PipelineEvent by Applications; Clause and OfferClause by Offers; AuditEntry by Audit
B. One shared log owns all history
X. Other (please specify)

[Answer]: A — approved in SRS v1.1, Data Models

### Question 3: Interactions
How do moves trigger interview cancellation and offer withdrawal?

A. Service calls inside one transaction
B. Events after commit
X. Other (please specify)

[Answer]: A — approved in SRS v1.1, Core Workflows

## Ambiguity Analysis

No ambiguity: every answer is an approved SRS decision.
