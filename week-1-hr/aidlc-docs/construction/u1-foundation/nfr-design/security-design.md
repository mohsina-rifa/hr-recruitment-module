# Security Design — u1-foundation

BMAD agent: Architect (Winston)

Designs for the U1 NFR requirements in `security-requirements.md`, `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` and `tech-stack-decisions.md`, following `rules.md`, `functional-spec.md`, `contract-summary.md`, `components.md` and the approved SRS v1.1. Everything runs in one Django process with one PostgreSQL database, locally only.

| Requirement | Design |
|---|---|
| NFR1.1 | Serializers validate every field (lengths in characters, enums, ranges, salary order); services raise `Invalid(field, msg)` for rules needing state (deadline, openings floor) |
| NFR1.2, NFR1.3 | One exception handler in `core/errors.py` maps every exception to the shared body using the SRS mapping table; 500 answers `server_error` with the request id, never a traceback (`DEBUG` false by default) |
| NFR5.1 | Django's default slow adaptive password hasher; passwords set only through `set_password` |
| NFR5.2 | All queries through the ORM; raw SQL forbidden by review and lint |
| NFR5.3 | Django template auto-escaping on; no `|safe` on user text; Alpine.js CSP build so no inline script evaluation |
| NFR5.4 | `CsrfViewMiddleware`; `csrf_protect` on the anonymous sign-in view; `ensure_csrf_cookie` on form pages; failure handler answers 403 `csrf_failed` |
| NFR5.5 | `core.auth.SessionAuth`, a `SessionAuthentication` subclass whose `authenticate_header()` returns `Session` so DRF answers 401 rather than 403, `IsRecruiter` and `IsInterviewer` permission classes (403), querysets scoped to the caller (404); `LoginRequiredMixin` and a role mixin on pages |
| NFR5.6 | Sign-in uses one generic 401 message for unknown email, wrong password and inactive user |
| NFR5.7 | Settings read from environment variables only; no secret has a default; `.env.example` committed, `.env` ignored; `.dockerignore` excludes `.git` and `.env` |
| NFR6.1 | Logging filter drops request bodies; log lines hold method, path, status, code and request id; audit `details` hold field names and non-personal values only |
| NFR14.1 | Model field max lengths plus serializer `max_length`; Unicode text stored as entered (NFC) |
| NFR4.1 | Database and connections in UTF-8; text kept as entered and compared after Unicode NFC normalisation; staff emails go through one shared normaliser, `accounts.models.normalise_staff_email` (NFC, trim, lower-case), used by sign-in lookup, user creation and the seed's absent-email check; templates declare UTF-8 and use fonts that render Bangla |
| NFR11.1 | Templates use real `<label>`s, native form controls and visible focus; the layout works from 360 px; the jobs panel has loading, empty and error states; status is shown in words; checked by AC1.4.16 and the sign-in and jobs-panel Playwright tests |
| NFR5.8 | Custom user model from the first migration; session cookie `HttpOnly` and `SameSite=Lax` |

**Security headers (SRS Security):** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, and a Content-Security-Policy allowing only same-origin scripts, styles and fonts, with no `unsafe-inline` scripts and no `unsafe-eval` (possible because Alpine's CSP build is used). HTTPS is not configured because the system runs locally only.
