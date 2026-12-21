# Reliability Requirements: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR3.1, NFR4.1, NFR5.1, NFR8.1), `functional-spec.md` (sections 3, 4, 7), `rules.md` (BR5.3 to BR5.5, BR5.9, BR5.14), U4 `rules.md` (BR4.2, BR4.10).
Requirement IDs traced here: NFR3.1, NFR4.1, NFR5.1, NFR8.1.

## Requirements for U5

| ID | Requirement | Source | Test |
|---|---|---|---|
| R5.1 | The week window is Sunday 00:00 Dhaka up to the next Sunday 00:00 Dhaka, half-open; Wednesday 16 December 2026 gives 13 to 20 December (NFR4.1; BR5.4; AC5.2.1). | NFR4.1 | Unit tests for the named dates |
| R5.2 | A Done at Sunday 13 December 00:00 Dhaka is in the window; one at Sunday 20 December 00:00 Dhaka is not; a Saturday inside is counted (NFR4.1; BR5.4, BR5.5; AC5.2.2 to AC5.2.4). | NFR4.1 | Unit tests for each named boundary |
| R5.3 | A Done is counted by its completion time, not its planned time (NFR4.1; BR5.5; AC5.2.5). | NFR4.1 | API test: planned in the window, completed after it, not counted |
| R5.4 | History times are shown in Dhaka time with the label "Dhaka time" (NFR4.1; BR5.9; AC4.3.5). Stored values stay in UTC. | NFR4.1 | Unit test for the label; API test for the stored value |
| R5.5 | Migrations for the history and follow-up triggers are the only schema path (NFR5.1; BR5.11, BR5.12). | NFR5.1 | `makemigrations --check` after the migration; trigger tests |
| R5.6 | Names of salespeople in Bangla are returned unchanged on the team page and history (NFR8.1; BR5.9). | NFR8.1 | API test with a Bangla salesperson name |
| R5.7 | An Overdue count and a Done count are never stored; each read recomputes them, so they cannot go stale (NFR3.1; BR5.6). | NFR3.1 | Test: a Done after a read is reflected on the next read |

## Out of scope for U5

- Backup and failover: not in the SRS.
