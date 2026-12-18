# Performance Design — u3-apply

BMAD agent: Architect (Winston)

Designs for U3's `performance-requirements.md`.

| NFR | Design |
|---|---|
| NFR9.3 | No cache and no benchmark; apply is one short transaction per request |
| NFR9.4 | `FILE_UPLOAD_MAX_MEMORY_SIZE` keeps Django's 2.5 MB default, so a larger CV arrives as a `TemporaryUploadedFile`; `detect_cv_type` reads from the file object and rewinds it once before the copy to storage; the copy uses the storage's chunked save. A test posts a 5 MB PDF and asserts the view received a temporary-file upload |
