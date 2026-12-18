# Security Requirements — u3-apply

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U3's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. U3 reuses U1's shared parts (error body, CSRF, time helpers, locking, logging); only what U3 adds or checks again is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR1.7 | Every apply field is validated on the server; failures answer one 422 naming each bad field (`full_name`, `email`, `cv`), checked after CSRF and the job lookup and before the open and duplicate checks (BR2.4) | AC3.1.6–AC3.1.8, AC3.1.10, AC3.3.2–AC3.3.5, AC3.3.7 |
| NFR5.13 | Apply is anonymous but needs a valid CSRF token; without one it answers 403 `csrf_failed`, saves nothing and stores no file | AC3.1.9 |
| NFR5.14 | The CV is judged by its content only: it must open as a PDF without a password and with at least one page, or as a Word document with a main document part; the name and declared type are ignored; any reader error answers 422 `cv`, never 500 | AC3.3.1–AC3.3.4 |
| NFR5.15 | CVs are stored outside the web root under generated random names, are never served by a public URL and are never executed or opened by the web server; the uploaded name is kept only as a cleaned label (path parts and control characters removed, at most 150 characters) | AC3.3.8 |
| NFR5.16 | A request body larger than 5 × 1024 × 1024 + 64 × 1024 bytes (the CV limit plus 64 KiB for the text fields and multipart framing) is refused before the body is parsed, so before the CSRF check reads it, with 422 naming `cv`; a body within that size but with a CV over 5 MB gets the normal 422 `cv` | AC3.3.7, plus a test with an oversize body |
| NFR5.19 | Reading a CV is bounded: a DOCX whose parts expand beyond 50 MB, or a PDF or DOCX that the reader cannot open within the reader's own limits, is refused with 422 `cv`; the reader never follows external links in the file | Unit test with a small zip bomb renamed `.docx` |
| NFR5.17 | Applicant text shown back on the form or the confirmation is escaped | AC3.1.4 |
| NFR6.5 | Apply writes no personal data (name, email, file name) to logs; it logs only the request id, job id, application id and result code | Log test on apply |

**Threats considered:** malicious or disguised uploads (renamed images, fake `%PDF-` text, XLSX as DOCX, password-protected PDFs), path traversal through the uploaded file name, public access to stored CVs, oversized uploads and DOCX zip bombs used to exhaust memory or disk, CSRF on an anonymous write, duplicate applications through case or spacing tricks, and personal data leaking into logs.
