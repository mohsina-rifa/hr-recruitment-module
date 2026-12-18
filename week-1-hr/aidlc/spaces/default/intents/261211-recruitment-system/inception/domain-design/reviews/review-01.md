## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-15
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/inception/domain-design/components.md > component Jobs (depends_on) and behaviour | Jobs says "hired < openings" is checked on every read and apply, and that openings cannot be set below "hired plus reserved" under the job row lock (also ADR-006). Hired comes from Applications and reserved comes from Offers. Jobs declares neither as a dependency, so the graph hides two more edges, Jobs to Applications and Jobs to Offers. Those would make Jobs, Applications and Offers a cycle, and only the Interviews and Offers cycles are called out. | Either declare Jobs to Applications and Jobs to Offers (with the symmetric dependents entries) and extend the "Deliberate cycles" note and ADR-002. Or state that Applications and Offers expose counts that Jobs reads through a narrow interface and that this stays inside the existing transaction rule. | New |
| R-02 | Major | aidlc/spaces/default/intents/261211-recruitment-system/inception/domain-design/components.md > entities AuditEntry, PipelineEvent, Offer (references to User) | Three entities reference User, which Accounts owns. Audit, Applications and Offers do not list Accounts in depends_on, and Accounts does not list them as dependents. Only Interviews declares it. The catalogue's reference graph and dependency graph therefore disagree. | Add Accounts to depends_on for Audit, Applications and Offers, with the symmetric dependents on Accounts. Or record these as data-level foreign keys only and say that in the rationale. Update the diagram, the text fallback and the summary table to match. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/domain-design/components.md > entities PipelineEvent, OfferClause | PipelineEvent has no reference to its parent Application, and OfferClause has none to its Offer. Both are child entities, so the parent relationship is missing from the catalogue. | Add the references: PipelineEvent to Application and OfferClause to Offer. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/domain-design/components.md > Component Diagram | Mermaid edge labels are cut mid-word ("publish, close and reopen entr", "must be at step In", "interviewer must have the inte"). | Use short whole-word labels. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/domain-design/components.md > component Core | Core owns the seed command, which loads Users, Jobs, Clauses and other entities it does not own, yet it has no dependency on them. Core is also described as having no business rules. | Note that seed data is loaded through the owning components, or move the seed command to a composition root. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/inception/domain-design/traceability.json > coverage | Each story is mapped to a component, but most are not mapped to the components that implement them. For example US1.1 maps only to Core. The mapping can't show the entities or rules a story exercises. | Optionally add secondary targets, or accept the mapping as is. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual structural check (no tool run) | Component names unique (8). Every referenced component is declared. depends_on and dependents are symmetric for all 8 components. Each of the 9 entities has one owner and an `id` identifier. Every reference target is a declared entity. The text fallback and summary table match the YAML. | Catalogue is well-formed apart from the dependency gaps above. |
| Cycle check (manual) | The only declared cycles are Applications to Interviews and Applications to Offers. Both are called out under "Deliberate cycles" and in ADR-002. | The cycles are deliberate and documented. The undeclared Jobs edges are finding 1. |
| Traceability (manual) | upstream_ids hold 39 distinct IDs: US1.1–1.5, 2.1–2.5, 3.1–3.4, 4.1–4.9, 5.1–5.6 and 6.1–6.10. All 39 have a coverage row with status OK and a declared component target. | Every story is covered. |
| ADR structure | ADR-001 to ADR-006 each have Context, Decision, Consequences and Alternatives Rejected. | Pass. |
| SRS consistency | Not checked line by line; the catalogue says it restates the SRS. The behaviours I read agree with the FR groups in the ADRs. | No contradiction found. |

### Summary

The catalogue is well-formed, all 39 stories are traced, and the ADRs are complete. The two Major findings are dependency edges that the entity references and the opening-limit rule imply but the graph leaves out. Neither makes the design unbuildable, and the advisory verdict is READY. The person should decide at the gate whether to have them added.
