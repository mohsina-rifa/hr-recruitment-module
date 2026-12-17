# Infrastructure Specification — u3-apply

BMAD agent: Architect (Winston)

Infrastructure for U3, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, `contract-summary.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only. U3 reuses U1's infrastructure: same `db` and `app` containers, `.env.example`, Makefile and `make test` gate.

## Changes from U2

| Item | Change |
|---|---|
| Containers | None. `db` and `app` as in U1 |
| Database | One migration creating the `Application` table with the `one_application_per_person` unique constraint on (job, email_key) and the snapshot order check (scalability-design NFR7.8) |
| CV storage | U1's `PRIVATE_MEDIA_ROOT` (container `/data/private` on the named `private_media` volume; host default `./build/private`) gains a `cvs/` folder, created on first use. It is outside the static folder, not mounted on any URL and not in the image (security-design NFR5.15). `docker compose down -v` removes it with the database, so CVs and applications always go together |
| Settings | None new: `PRIVATE_MEDIA_ROOT` is already in `.env.example`. `FILE_UPLOAD_MAX_MEMORY_SIZE` keeps Django's default in code (performance-design NFR9.4) |
| Middleware | The apply body-size guard is listed before `CsrfViewMiddleware` (security-design NFR5.16) |
| Dependencies | `pypdf` and `python-docx` added to `pyproject.toml`, then `requirements.txt` regenerated with hashes by `make lock` (never edited by hand, because the Dockerfile installs with `--require-hashes`), checked by `make audit` |
| Static files | `static/js/apply-form.js` served by WhiteNoise from the existing static folder |
| Test fixtures | Small real PDF and DOCX files, a renamed PNG, an XLSX, a fake `%PDF-` text file, an encrypted PDF and a small zip bomb are committed under `app/applications/tests/fixtures/`; the 5 MB and 5 MB + 1 files are generated in the tests, not committed |
| Seed | `seed_applications` runs after the jobs seed when `SEED_ON_START=true` and no application exists, using two committed seed CVs (reliability-design NFR12.10). A database seeded before U3 gets applications on its next start, because the check is on applications, not jobs; it adds nothing once any application exists |
| `.dockerignore` | Unchanged; already excludes `.git`, `.env` and `build/`, so no host CVs enter the image. The test fixtures and the two seed CVs sit under `app/` and so are copied into the image; they are small invented files with no personal data, and the seed needs its two CVs at start-up |
