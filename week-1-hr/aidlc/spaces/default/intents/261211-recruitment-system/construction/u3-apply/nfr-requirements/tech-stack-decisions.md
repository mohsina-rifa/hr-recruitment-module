# Tech Stack Decisions — u3-apply

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U3's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U3 adds is listed.

| ID | Area | Choice | Why |
|---|---|---|---|
| NFR5.18 | CV type check | pypdf for PDF (open, refuse when encrypted and not openable without a password, at least one page) and python-docx for DOCX (open the main document part), as named in the unit plan and the SRS Tech Stack | AC3.3.1–AC3.3.4 |
| NFR4.3 | Bangla names | NFC-normalise and trim the full name; store and show it unchanged otherwise; length counted in Unicode characters | AC3.1.4, AC3.1.7 |
| NFR14.3 | Input limits | full name 1–150 characters, email up to 254, CV 1 byte to 5 × 1024 × 1024 bytes, checked on the server | AC3.1.6, AC3.1.7, AC3.1.10, AC3.3.5–AC3.3.7 |
| NFR11.5 | Apply form | Server-rendered form inside the U2 job page that works without JavaScript; a small Alpine.js (CSP build, as in U1) script adds the browser file check, sending state and no-reload send; real labels, messages linked to fields, focus on the first error | AC3.4.1, AC3.4.2, AC3.4.5–AC3.4.7 |
| NFR10.3 | API contract | `POST /public/jobs/{id}/applications` (multipart) added to the committed `openapi.yaml`, checked by the U1 test | AC1.1.5 |
| NFR13.4 | Quality | Same tools and limits as U1 (Ruff, djLint, ESLint, jscpd, pip-audit, npm audit); new dependencies pypdf and python-docx locked with no known high or critical vulnerability | NFR13 |
