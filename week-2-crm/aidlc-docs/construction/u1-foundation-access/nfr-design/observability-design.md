# Observability Design: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `observability-requirements.md` (O1.1, O1.3, O1.4, O1.5), `security-design.md` (S1.6).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| O1.1 | Request log middleware | Writes method, path, status and time; never the body, headers or cookies |
| O1.3 | API error handler | Logs the error class and the request path; no personal data |
| O1.4 | Test command | Coverage report for the API and for the web screen written to the report folders on every run |
| O1.5 | Compose health checks | Each service reports healthy once its check passes |

## Log filter (shared with S1.6)

- A single filter removes values of password, token and cookie fields before any log line is written.
- The filter applies to every handler, so a new log call cannot bypass it.
