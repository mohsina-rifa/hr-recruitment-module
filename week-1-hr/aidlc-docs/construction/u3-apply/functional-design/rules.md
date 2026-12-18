# Business Rules — u3-apply

BMAD agent: Architect (Winston)

Sources: `requirements.md` FR3.1–FR3.7, FR1.6, NFR4, NFR5, NFR11, NFR14; `stories.md` US3.1–US3.4; `contract-summary.md` C1 (error codes), C6 (`ApplyService.apply(job_id, full_name, email, cv, now)`), C9 (`one_application_per_person`, lock order); answers Q1–Q5 (all A).

```yaml
rules:
  - id: BR1.1
    statement: "Only an open job takes applications."
    category: constraint
    applies_to: "POST /api/v1/public/jobs/{id}/applications"
    trigger: "apply"
    logic: "IF the job does not exist or is draft THEN 404 not_found; under the job row lock, IF job_is_open(job, now, hired) is false (closed, at or after 18:00 UTC on the deadline date, or full) THEN 409 conflict; nothing is saved and no file is kept"
    violation: "404, 409 conflict"
    source: [FR3.1, FR1.3]
  - id: BR1.2
    statement: "A new application starts at step Applied."
    category: policy
    applies_to: "apply"
    trigger: "apply succeeds"
    logic: "IF every check passes THEN create the application with step = applied, version = 1, created_at = now and answer 201"
    violation: "none"
    source: [FR3.7]
  - id: BR1.3
    statement: "The application keeps the job's salary and type as they were."
    category: calculation
    applies_to: "Application snapshot fields"
    trigger: "apply succeeds"
    logic: "IF the application is created THEN copy salary_min, salary_max and employment_type from the job read under the lock; later job edits never change them"
    violation: "none"
    source: [FR3.6, FR1.6]
  - id: BR1.4
    statement: "Apply checks CSRF, like every write."
    category: authorization
    applies_to: "apply"
    trigger: "apply"
    logic: "IF the CSRF token is missing or wrong THEN 403 csrf_failed before any other check; nothing is saved and no file is stored. Apply needs no sign-in"
    violation: "403 csrf_failed"
    source: [NFR5]
  - id: BR2.1
    statement: "Full name is 1 to 150 characters."
    category: validation
    applies_to: "full_name"
    trigger: "apply"
    logic: "NFC-normalise and trim; IF empty OR longer than 150 Unicode characters THEN 422 naming full_name; Bangla and English are kept as typed"
    violation: "422 validation_error"
    source: [FR3.1, NFR14, NFR4]
  - id: BR2.2
    statement: "Email is a plausible address of at most 254 characters."
    category: validation
    applies_to: "email"
    trigger: "apply"
    logic: "Trim; IF empty OR longer than 254 characters OR not exactly one @ with text on both sides THEN 422 naming email"
    violation: "422 validation_error"
    source: [FR3.1, NFR14]
  - id: BR2.3
    statement: "The form asks only for full name, email and CV."
    category: policy
    applies_to: "apply form and API"
    trigger: "apply"
    logic: "The form shows exactly these three fields; any other field sent is ignored; there is no phone field"
    violation: "none"
    source: [FR3.1]
  - id: BR2.4
    statement: "Field checks report every bad field at once, in a fixed order."
    category: validation
    applies_to: "apply"
    trigger: "apply"
    logic: "After CSRF and the job lookup, check full_name, email and cv together; IF any fails THEN one 422 naming each failing field, before the open check and the duplicate check"
    violation: "422 validation_error"
    source: [FR3.5]
  - id: BR3.1
    statement: "One application per person per job, for good."
    category: constraint
    applies_to: "Application (job, email_key)"
    trigger: "apply"
    logic: "email_key = NFC, trim, lower case of email by the shared helper; IF an application with the same job and email_key exists, at any step including Rejected and Withdrawn, THEN 409 duplicate_application; the database constraint one_application_per_person decides when two arrive at once, so exactly one is saved"
    violation: "409 duplicate_application"
    source: [FR3.2]
  - id: BR3.2
    statement: "The same person may apply to different jobs."
    category: policy
    applies_to: "apply"
    trigger: "apply"
    logic: "IF the email_key matches only applications to other jobs THEN the application is accepted"
    violation: "none"
    source: [FR3.2]
  - id: BR3.3
    statement: "A refused application leaves no CV file behind."
    category: constraint
    applies_to: "CV storage"
    trigger: "apply refused or fails after the file is written"
    logic: "The file is written under its generated name inside the apply transaction; IF the transaction does not commit (duplicate, closed job, any error) THEN the file is deleted; a file is only kept with a committed application"
    violation: "none"
    source: [FR3.2, NFR5]
  - id: BR4.1
    statement: "The CV is 1 byte to 5 MB."
    category: validation
    applies_to: "cv"
    trigger: "apply"
    logic: "IF no file OR size = 0 OR size > 5 x 1024 x 1024 bytes THEN 422 naming cv; exactly 5 x 1024 x 1024 bytes is accepted"
    violation: "422 validation_error"
    source: [FR3.4]
  - id: BR4.2
    statement: "The CV is a real PDF or DOCX, judged by its content."
    category: validation
    applies_to: "cv"
    trigger: "apply"
    logic: "Ignore the file name and declared type. IF the PDF reader opens it without a password and finds at least one page THEN kind = pdf; ELSE IF it opens as a Word document with a main document part THEN kind = docx; ELSE 422 naming cv. A password-protected PDF, a cut-off PDF, a text file starting %PDF-, an image or an XLSX are refused (Q4 A)"
    violation: "422 validation_error"
    source: [FR3.3]
  - id: BR4.3
    statement: "The CV is private."
    category: authorization
    applies_to: "CV storage"
    trigger: "apply succeeds"
    logic: "Store outside the web root under a generated random name; no public URL serves it; keep a cleaned original name (path parts and control characters removed, at most 150 characters) as information only (Q3 A); the file is never executed or opened by the web server"
    violation: "none"
    source: [NFR5]
  - id: BR5.1
    statement: "The browser checks the CV before upload, and the server checks again."
    category: validation
    applies_to: "apply form"
    trigger: "submit with JavaScript on"
    logic: "IF the chosen file is larger than 5 MB THEN show beside the CV field that it must be 5 MB or smaller and send nothing; IF its extension is not .pdf or .docx THEN ask for PDF or DOCX beside the field and send nothing; the server repeats every check (BR4.1, BR4.2)"
    violation: "message beside cv"
    source: [FR3.5]
  - id: BR5.2
    statement: "No answer is lost on any error."
    category: policy
    applies_to: "apply form"
    trigger: "apply refused"
    logic: "IF the server answers 422 or 409 THEN the typed full name and email stay in the form (with or without JavaScript), each message sits beside its field, a 409 duplicate says the person has already applied to this job, and focus moves to the first field in error with the message linked to it; the CV must be chosen again only because browsers cannot refill a file field"
    violation: "none"
    source: [FR3.5, NFR11]
  - id: BR5.3
    statement: "The form works without JavaScript and is better with it."
    category: policy
    applies_to: "apply form"
    trigger: "page load"
    logic: "The form is a normal multipart form posting to the job page and works without JavaScript; with JavaScript on it runs BR5.1 checks, sends without reload, and while sending the button shows a sending state and cannot be pressed twice (Q1 A)"
    violation: "none"
    source: [FR3.5, NFR11]
  - id: BR5.4
    statement: "Success replaces the form with a confirmation."
    category: policy
    applies_to: "job page"
    trigger: "apply succeeds"
    logic: "IF the application is created THEN the job page shows a confirmation in place of the form; a reload shows the form again and a second try answers 409 with the already-applied message (Q5 A)"
    violation: "none"
    source: [FR3.5]
  - id: BR6.1
    statement: "The seed adds applications through the apply service."
    category: policy
    applies_to: "seed"
    trigger: "start with SEED_ON_START=true and no application exists"
    logic: "IF no application exists THEN create a few invented applications at step applied on seeded open jobs through ApplyService with small real PDF and DOCX files; IF any application exists THEN add, change and delete nothing"
    violation: "none"
    source: [FR8]
```

## Summary

| Area | Rules | Stories |
|---|---|---|
| Open job, step, snapshot, CSRF | BR1.1–BR1.4 | US3.1 |
| Field checks | BR2.1–BR2.4 | US3.1 |
| Once per job, storage cleanup | BR3.1–BR3.3 | US3.2 |
| Real CV, size, privacy | BR4.1–BR4.3 | US3.3 |
| Form behaviour | BR5.1–BR5.4 | US3.4 |
| Seed | BR6.1 | US3.1 |

Check order on apply: CSRF (403) → job exists and is not draft (404) → field and CV checks (422, all at once) → take the job row lock → open check (409 `conflict`) → write the file and insert the application (409 `duplicate_application` on the constraint) → commit, or delete the file.
