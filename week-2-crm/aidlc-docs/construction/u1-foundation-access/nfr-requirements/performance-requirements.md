# Performance Requirements: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR7.1, NFR9.1), `stories.md` (US1.5 AC2), `functional-spec.md`.

## Position

The SRS sets no numeric response-time target. U1 adds none, so no target is invented.

## Requirements for U1

| ID | Requirement | Source | Test |
|---|---|---|---|
| P1.1 | The login page and main layout are readable and usable at 375 px wide. | NFR9.1; US1.5 AC2 | Screen check at 375 px in the end-to-end run |
| P1.2 | No U1 page loads a list of unbounded length. U1 has no list; the paging rule (50 per page) applies from U2 and U4. | NFR7.1 | Not applicable to U1; checked in U2 and U4 |

## Out of scope for U1

- Response-time targets for lists and the worklist (NFR7.1 paging is in U4).
