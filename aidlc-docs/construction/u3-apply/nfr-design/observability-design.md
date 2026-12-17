# Observability Design — u3-apply

BMAD agent: Architect (Winston)

Designs for U3's `observability-requirements.md`.

| NFR | Design |
|---|---|
| NFR6.6 | `applications.services` logs one JSON event `application.apply` with `request_id` (from U1's middleware), `job_id`, `application_id` (when created) and `result` in `created`, `csrf_failed`, `not_found`, `validation_error`, `conflict`, `duplicate_application`, `try_again`; a log test captures it and asserts no name, email or file name appears |
| NFR1.8 | Both apply views raise `core.errors` exceptions, so the shared error body (`code`, `message`, `fields`) is used; the page view maps the same exceptions to messages beside the fields |
