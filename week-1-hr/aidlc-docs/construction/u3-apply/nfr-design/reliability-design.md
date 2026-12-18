# Reliability Design — u3-apply

BMAD agent: Architect (Winston)

Designs for U3's `reliability-requirements.md`.

| NFR | Design |
|---|---|
| NFR2.3 | `ApplyService.apply(job_id, full_name, email, cv, now)` takes `now` from the view (`now_utc()`) and passes it to `job_is_open`; tests call the service at 17:59:59 and 18:00:00 UTC on the deadline date |
| NFR12.8 | The CV is saved to storage after the checks and before `with locked():`, so the file copy does not hold the job lock; a `try/except BaseException` wraps the whole `with locked():` block (so it also sees the `TryAgain` that `locked()` raises on exit), deletes the stored name with a delete that ignores a missing file, and re-raises; a crash before commit can leave an unreferenced file under `PRIVATE_MEDIA_ROOT/cvs`, accepted as in the requirement |
| NFR12.9 | `snapshot_salary_min`, `snapshot_salary_max` and `snapshot_employment_type` are copied from the locked job row; no code path updates them (no serializer field, no service writes them after create); AC3.1.3 edits the job and re-reads the application |
| NFR12.10 | `applications.seed.seed_applications(now)` runs after the jobs seed, returns at once when `Application.objects.exists()`, and otherwise calls `ApplyService.apply` for a few invented people on open seeded jobs with small real PDF and DOCX fixtures committed in the repo; it has no update or delete path; tests compare every application row and the CV folder before and after a second run |
| NFR11.4 | The page view re-renders the job page with the bound form (name and email filled, CV empty) and the status of the error (422 or 409); the script keeps the inputs untouched and only adds messages |
