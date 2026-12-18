# Security Design — u3-apply

BMAD agent: Architect (Winston)

Designs for U3's `security-requirements.md`, following U3's `functional-spec.md`, `contract-summary.md` and the approved SRS v1.1. U3 reuses U1's `core/errors.py`, `core/auth.py` (CSRF), `core/locking.py` and the JSON logger.

| NFR | Design |
|---|---|
| NFR1.7 | `ApplySerializer` validates `full_name`, `email` and `cv` together and raises one `Invalid` carrying every failing field; `ApplyService.apply` runs it after the CSRF check and the job lookup and before taking the lock, so the order of BR2.4 holds |
| NFR5.13 | The API view and the `/jobs/{id}/apply` page view are anonymous but use U1's CSRF check (`CsrfChecked`); the page form carries `{% csrf_token %}` and the script sends `X-CSRFToken`; the check runs before any file is written |
| NFR5.14 | `applications.cv.detect_cv_type(file)`: try `pypdf.PdfReader`; if it is encrypted and `decrypt("")` fails, or it has no pages, it is not a PDF; else try `docx.Document`; any exception from either reader is caught and becomes `Invalid(cv)`; the name and content type sent by the browser are never read |
| NFR5.15 | The `cvs/` folder under U1's existing `PRIVATE_MEDIA_ROOT` setting (container `/data/private`, the `private_media` volume) is a private `FileSystemStorage` with no `base_url`; the stored name is `uuid4().hex` plus `.pdf` or `.docx`; `cv_original_name` is `clean_filename(name)`: take the last path part, drop control characters, cut to 150 characters, fall back to `cv.<type>` |
| NFR5.16 | A small middleware listed before `CsrfViewMiddleware` (which parses multipart bodies to find the form token) compares `Content-Length` on the two apply addresses with 5 × 1024 × 1024 + 64 × 1024: on the API it answers 422 naming `cv` in the shared error body; on the page address it answers 422 with the job page and the size message beside the CV field, since no answers can be read from an unparsed body. A chunked or false `Content-Length` is still streamed to a temporary file and then refused by the serializer's size check. The API view sets `parser_classes = [MultiPartParser]`, because the project's default parser is JSON only |
| NFR5.17 | Django templates escape the kept `full_name` and `email` on the form and the confirmation; no `safe` filter is used |
| NFR5.18 | `pypdf` and `python-docx` pinned in `requirements.txt` and the lock file; no other parser is added |
| NFR5.19 | Before `docx.Document`, `detect_cv_type` opens the file with `zipfile` and refuses it when the sum of `file_size` of its members is over 50 MB or it has more than 1,000 members; `pypdf` has no expanded-size bound, so its input stays bounded only by the 5 MB file limit and its own default object limits, and only the page count is read (no page content is extracted); no external relationships in the DOCX are followed |
| NFR6.5 | The apply log event carries only request id, job id, application id and result code; the serializer error body names fields but never echoes values |

**Not stored on purpose:** the browser's content type, the original path, and any field other than full name, email and CV.
