# Reliability Design: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `reliability-requirements.md` (R4.1 to R4.5), `logical-components.md`, `rules.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| R4.1 | Dhaka date read per request | `time_core` reads the current Dhaka date at each call; no cached value. |
| R4.2 | UTC range from the Dhaka day | A Dhaka day D is the UTC range from D-1 18:00 to D 18:00; 17:30 UTC on 18 December falls on 18 December Dhaka, and 18:00 UTC on 18 December falls on 19 December Dhaka. |
| R4.3 | Unicode-safe display | Lead names and notes are returned unchanged (UTF-8). |
| R4.4 | Empty group message | The template shows the plain text when `results` is empty. |
| R4.5 | No migration | U4 adds no table or index, so no migration is written; `makemigrations --check` confirms this. The Compose and Makefile targets are unchanged. |

## Not designed in U4

- Backup and failover: not in the SRS.

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (see logical-components.md for the mapping).
