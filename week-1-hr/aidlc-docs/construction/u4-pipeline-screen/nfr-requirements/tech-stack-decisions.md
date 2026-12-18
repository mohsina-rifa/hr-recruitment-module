# Tech Stack Decisions — u4-pipeline-screen

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U4's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U4 adds no new dependency. Only what U4 adds is listed.

| ID | Area | Choice | Why |
|---|---|---|---|
| NFR4.4 | Bangla reasons | Reasons are NFC-normalised and trimmed, stored and shown unchanged otherwise, with length counted in Unicode characters | AC4.3.5 |
| NFR14.4 | Input limits | Move reason 1–500 characters when required, at most 500 when optional, checked on the server | AC4.3.4 |
| NFR11.6 | Recruiter applicants panel | A server-rendered page with the first page in the HTML, plus Alpine.js (the vendored CSP build, as in U1 and U2) for filters, paging, the Move dialog and the history panel (Q1 A). It shows loading, empty and error states, and filters stay in the link. | AC4.1.3, AC4.1.7, AC4.1.9, AC4.1.12, AC4.1.13 |
| NFR11.7 | Dialogs and keyboard | Native `<dialog>` elements with real labels. Focus moves into a dialog, Escape closes it, and focus returns to its button. Steps are written in words, never shown by colour alone. Rows stack below 600 px. | AC4.1.10, AC4.6.4, Playwright keyboard run |
| NFR10.4 | API contract | `GET /applications`, `GET /applications/{id}`, `POST /applications/{id}/moves`, `GET /applications/{id}/history` and `GET /applications/{id}/cv` are added to the committed `openapi.yaml` and checked by the U1 test | AC1.1.5 |
| NFR13.5 | Quality | The same tools and limits as U1 (Ruff, djLint, ESLint, jscpd, pip-audit, npm audit); no new dependency | NFR13 |
