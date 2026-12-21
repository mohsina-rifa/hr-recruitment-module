# Observability Design: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `observability-requirements.md` (O5.1 to O5.3), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| O5.1 | Request log middleware and log filter (U1) | Team and history requests log method, path, status and time only; the note, outcome, reason and history detail are not logged. |
| O5.2 | Test command and coverage config | `make test` writes the reports including U5 code; the floors stay. |
| O5.3 | Compose health checks | Both services stay healthy with the new triggers. |

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (mapping in logical-components.md).
