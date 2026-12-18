# Tech Stack Decisions — u5-interviews

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U5's `functional-spec.md` and `rules.md`, `contract-summary.md` (C1, C7, C9) and the approved SRS v1.1. Only what U5 adds is listed. U5 adds no new dependency.

| ID | Area | Choice | Why |
|---|---|---|---|
| NFR4.5 | Bangla text | Notes and reasons are NFC-normalised and trimmed, and otherwise stored and shown unchanged. Length is counted in Unicode characters. | NFR4 |
| NFR14.5 | Input limits | Cancel reason at most 500 characters, optional. Completion note 1–1,000 characters, required (Q4 A). Both are checked on the server. | AC5.4.8, AC5.5.5 |
| NFR11.8 | Interviews pages | The Interviews page and My interviews are server-rendered with their first page in the HTML, plus Alpine.js (the vendored CSP build) for filters, paging and dialogs, as in U2 and U4. They show loading, empty and error states, and the filters stay in the link. | AC5.4.11–AC5.4.13, AC5.5.9, AC5.5.12 |
| NFR11.9 | Dialogs and keyboard | The Schedule, Reschedule, Cancel and Complete dialogs are native `<dialog>` elements with real labels and the same focus handling as U4. They use date and time inputs in Dhaka time. Rows are readable at 360 px. | AC5.5.8, a Playwright keyboard run |
| NFR10.5 | API contract | The interview, my-interview and interviewer-list endpoints are added to the committed `openapi.yaml` and checked by the U1 test. | AC1.1.5 |
| NFR13.6 | Quality | The same tools and limits as U1. Clash constraints use PostgreSQL `btree_gist`, which U1 already installs. | NFR13 |
