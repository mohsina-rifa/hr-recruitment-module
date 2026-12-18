# Observability Requirements — u6-offers

BMAD agent: Architect (Winston)

Derived from:
- `requirements.md` (NFR1–NFR14);
- U6's `functional-spec.md` and `rules.md`;
- `contract-summary.md` (C5, C8, C9);
- the approved SRS v1.1.

Only what U6 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR6.13 | Each offer write logs one line, `offer.<action>`, holding ids and the result only. It never holds names, salaries, clause text or reasons. A pipeline withdrawal logs its line only after the move commits. | A log test with caplog |
| NFR6.14 | Audit entries record the actor, the action (`offer.created`, `offer.updated`, `offer.sent`, `offer.responded`, `offer.expired` or `offer.withdrawn`), the offer id and the status and date changes. A direct withdrawal also records its reason. | AC6.3.6, AC6.4.6, AC6.10.4 |
