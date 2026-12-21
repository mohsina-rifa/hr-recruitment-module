# Reliability Design: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `reliability-requirements.md` (R5.1 to R5.7), `logical-components.md`, `rules.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| R5.1 and R5.2 | Week window | The window is Sunday 00:00 Dhaka up to the next Sunday 00:00, half-open, converted to UTC for the filter. |
| R5.3 | Completion-time filter | The Done count filters on `completed_at`, not the planned time. |
| R5.4 | Dhaka label | History times use the U4 label helper; storage stays UTC. |
| R5.5 | Migrations | The history and follow-up trigger changes are migrations; `makemigrations --check` confirms the state. |
| R5.6 | Unicode-safe names | Bangla salesperson names are returned unchanged. |
| R5.7 | Computed on read | Counts are recomputed on each read, so they cannot go stale. |

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (mapping in logical-components.md).
