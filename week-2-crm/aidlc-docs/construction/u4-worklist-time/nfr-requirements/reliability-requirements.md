# Reliability Requirements: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR3.1, NFR4.1, NFR5.1, NFR8.1), `functional-spec.md`, `rules.md` (BR4.2, BR4.3, BR4.10, BR4.12).

## Requirements for U4

| ID | Requirement | Source | Test |
|---|---|---|---|
| R4.1 | The current Dhaka date is read on every request. A refresh after midnight Dhaka uses the new day. | NFR4.1; BR4.3; AC4.2.4 | Unit test with a clock at 23:59 and 00:00 Dhaka |
| R4.2 | A follow-up at 17:30 UTC on 18 December shows 23:30 on 18 December in Dhaka; a follow-up at 18:00 UTC on 18 December is in the next Dhaka day's list. | NFR4.1; BR4.2, BR4.10; AC4.3.1, AC4.2.2 | Unit tests for both named cases |
| R4.3 | Lead names and notes in Bangla are shown unchanged on the worklist. | NFR8.1; BR4.10 | API test with a Bangla lead name in the worklist response |
| R4.4 | An empty group shows the plain text message; the page does not fail. | BR4.12; AC4.1.4 | Screen test: empty section shows the message |
| R4.5 | Migrations: U4 adds no table or index. | NFR5.1 | Migration check: `makemigrations --check` reports no change |

## Out of scope for U4

- Backup and failover: not in the SRS.
