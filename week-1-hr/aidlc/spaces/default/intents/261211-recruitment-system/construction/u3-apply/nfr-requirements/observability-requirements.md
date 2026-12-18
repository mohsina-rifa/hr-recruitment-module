# Observability Requirements — u3-apply

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U3's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U3 adds is listed.

| ID | Requirement |
|---|---|
| NFR6.6 | Apply logs one `application.created` or refusal event with the request id, job id, application id (when created) and result code (`created`, `csrf_failed`, `not_found`, `validation_error`, `conflict`, `duplicate_application`, `try_again`); no name, email or file name (see NFR6.5) |
| NFR1.8 | Apply's 4xx and 5xx API answers use the shared error body with a stable `code` and, for 422, the failing field names |
