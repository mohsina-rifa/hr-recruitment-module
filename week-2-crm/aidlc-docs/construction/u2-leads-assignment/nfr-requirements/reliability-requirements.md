# Reliability Requirements: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR1.1, NFR3.1, NFR4.1, NFR5.1, NFR8.1, FR8.1), `stories.md` (US2.1 to US2.3), `functional-spec.md` (sections 3, 4, 8), `rules.md` (BR2.6, BR2.10, BR2.11).

## Requirements for U2

| ID | Requirement | Source | Test |
|---|---|---|---|
| R2.1 | Creating a lead and writing its CREATED event run in one transaction: both are saved or neither is. | NFR1.1; BR2.6; AC2.1.4 | Forced failure on the event write leaves no lead |
| R2.2 | A reassignment stores the new owner and writes its REASSIGNED event in one transaction; a refused request changes nothing and writes no event. | NFR1.1; BR2.10; AC2.3.1, AC2.3.3 | API tests: success writes one event; each refusal leaves the lead and the event count unchanged |
| R2.3 | Two reassignments of the same lead at the same time give one owner change: the lead row is locked first and the second request sees the new owner. | NFR1.1; BR2.11; AC2.3.5 | Two concurrent requests: one change is applied and the second is answered from the new state |
| R2.4 | The `lead` and `lead_event` tables are created only through migrations. | NFR5.1; US1.1 AC4 | Schema check after a migration run |
| R2.5 | Sample leads load only when no leads exist, so a restart does not duplicate them. | NFR5.1; US1.1 AC3 | Seed run twice; lead count unchanged |
| R2.6 | An unexpected error never stops the server; the request fails with a generic 500 and a later good request works. | NFR3.1; BR1.7 | Forced-error API test, then a second good request |
| R2.7 | Times are stored in UTC (`created_at`, `occurred_at`) and shown in Dhaka time. | NFR4.1; entities.md | Unit test of the display conversion; stored value check |
| R2.8 | Lead names in Bangla or English are stored and returned as entered. | NFR8.1; BR2.5 | API test with a Bangla name |

## Out of scope for U2

- Backup, failover and disaster recovery: not in the SRS.
