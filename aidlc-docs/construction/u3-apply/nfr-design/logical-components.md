# Logical Components — u3-apply

BMAD agent: Architect (Winston)

Designs for the U3 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following U3's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U3 reuses U1's shared parts (`core/errors.py`, `core/auth.py`, `core/time.py`, `core/locking.py`, the JSON logger) and U2's `jobs.rules.job_is_open` and job page, and adds only what is listed here.

| Component | Role | Failure domain | NFR patterns applied |
|---|---|---|---|
| `applications.models` | `Application` with `one_application_per_person` | database | Named constraint decides duplicates |
| `applications.rules` | `normalise_email` (NFC, trim, lower; same rule as staff emails) | none | Pure |
| `applications.cv` | `detect_cv_type`, `clean_filename`, the private `cv_storage` | per file | Content check, size and zip limits, generated names |
| `applications.serializers` | `ApplySerializer` for the three fields | per request | All bad fields in one 422 |
| `applications.services` | `ApplyService.apply(job_id, full_name, email, cv, now)` | One transaction under the job row lock | Lock order, savepoint insert, file cleanup on failure, snapshot |
| `applications.api` | `POST /api/v1/public/jobs/{id}/applications` | per request | Anonymous with CSRF, shared error body |
| `applications.views` | `POST /jobs/{id}/apply` page view and the form on the U2 job page | per request | Works without JavaScript; 303 on success, error status on refusal |
| `applications.middleware` | Body size guard on the two apply addresses | per request | Refuse before parsing |
| `static/js/apply-form.js` | Browser file check, sending state, no-reload send | browser | Progressive enhancement |
| `applications.seed` | `seed_applications(now)` | start-up | Only when no application exists |

The blast radius stays a single request: each apply is one transaction under one job lock, and its file lives or dies with that transaction.
