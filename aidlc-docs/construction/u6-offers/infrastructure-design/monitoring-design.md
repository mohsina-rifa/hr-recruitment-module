# Monitoring Design — u6-offers

BMAD agent: Architect (Winston)

Infrastructure for U6, from these inputs:
- its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`;
- its `functional-spec.md`;
- `components.md` and `contract-summary.md`;
- the approved SRS v1.1 Deployment section and `team.md` Deployment.

It runs locally only.

| Signal | Source | Use |
|---|---|---|
| `offer.create`, `offer.update`, `offer.send`, `offer.respond`, `offer.withdraw` and `offer.expire` log events, each with `result` | app stderr (JSON, with the request id) | Count offer actions by result (`ok`, `conflict`, `open_offer_exists`, `invalid`, `try_again`, `csrf_failed`). Many `conflict` results on send point to a full job. The events log ids only (observability-design NFR6.13). |
| `offer.*` audit entries | database | Who created, changed, sent, recorded a response for, or withdrew each offer, and whether the pipeline withdrew it (observability-design NFR6.14). |
| `/api/v1/health` | U1 | The single health signal, unchanged. |

There is no alerting, because the system runs locally only (team.md Deployment).
