# Entities — u3-apply

BMAD agent: Architect (Winston)

U3 adds one stored entity, `Application`, owned by Applications. It reads U1's `Job` and uses U2's derived `JobOpenState`. Two derived, never-stored views describe the apply request and the CV check. Sources: `unit-of-work.md` (U3), `stories.md` (US3.1–US3.4), `requirements.md` (FR1.6, FR3.1–FR3.7, FR4.1, NFR4, NFR5, NFR11, NFR14), `components.md` (Applications), `contract-summary.md` (C1, C6, C9) and the answers in `functional-design-questions.md` (all A).

```yaml
entities:
  - name: Application
    owner: Applications
    description: "One person's application to one job. Created by apply at step applied; later steps are moved by U4."
    attributes:
      - {name: id, type: integer, required: true, unique: true}
      - {name: job, type: reference, required: true, references: Job, constraints: "the job must be open (JobOpenState.is_open) when the application is created"}
      - {name: full_name, type: string, required: true, min: 1, max: 150, constraints: "NFC-normalised, trimmed; Bangla and English kept unchanged; length in Unicode characters"}
      - {name: email, type: string, required: true, max: 254, constraints: "as typed after trimming; must contain one @ with text on both sides"}
      - {name: email_key, type: string, required: true, constraints: "Applications' normalise_email(email) (contract C6): NFC, trim, lower case, the same rule as staff emails (Q2 A)"}
      - {name: cv_file, type: string, required: true, unique: true, constraints: "generated random name in private storage outside the web root; never derived from the uploaded name"}
      - {name: cv_original_name, type: string, required: true, max: 150, constraints: "cleaned copy of the uploaded name: path parts and control characters removed, cut to 150 characters; 'cv' plus the extension of cv_type when nothing is left; information only (Q3 A)"}
      - {name: cv_type, type: enum, required: true, allowed: [pdf, docx], constraints: "decided from the file's content, not its name or declared type"}
      - {name: cv_size, type: integer, required: true, min: 1, max: 5242880, constraints: "bytes"}
      - {name: snapshot_salary_min, type: integer, required: true, min: 0, constraints: "copied from the job at creation; never changed afterwards"}
      - {name: snapshot_salary_max, type: integer, required: true, min: 0, constraints: "copied from the job at creation; never changed afterwards"}
      - {name: snapshot_employment_type, type: enum, required: true, allowed: [permanent, contract], constraints: "copied from the job at creation; never changed afterwards"}
      - {name: step, type: enum, required: true, allowed: [applied, screening, interview, offer, hired, rejected, withdrawn], default: applied, constraints: "U3 only creates applied"}
      - {name: rejected_from, type: enum, required: false, allowed: [applied, screening, interview, offer], constraints: "empty on creation; set and used by U4 for undoing a rejection"}
      - {name: version, type: integer, required: true, default: 1, constraints: "used by U4 for stale-move checks"}
      - {name: created_at, type: datetime, required: true, constraints: "UTC, the now passed to apply"}
    entity_constraints:
      - "one_application_per_person: unique (job, email_key), for every step, so Rejected or Withdrawn applicants cannot apply again"
      - "snapshot_salary_min <= snapshot_salary_max"
    relationships:
      - {to: Job, cardinality: "many-to-one", direction: "Application belongs to one Job"}
  - name: ApplyRequest
    owner: Applications
    description: "What the job seeker sends; never stored as such."
    attributes:
      - {name: full_name, type: string, required: true}
      - {name: email, type: string, required: true}
      - {name: cv, type: file, required: true}
      - {name: csrf_token, type: string, required: true}
  - name: CvCheck
    owner: Applications
    description: "The result of checking an uploaded file; never stored."
    attributes:
      - {name: size, type: integer, required: true, constraints: "1 to 5 x 1024 x 1024 bytes inclusive"}
      - {name: kind, type: enum, required: false, allowed: [pdf, docx], constraints: "empty when the file is neither"}
      - {name: readable, type: boolean, required: true, constraints: "PDF: the reader opens it without a password and finds at least one page (Q4 A); DOCX: a Word document with a main document part opens"}
```

**Summary.** `Application` is the only new table. Its identity for the once-per-job rule is the job plus a normalised email key, enforced by the named database constraint `one_application_per_person`. The CV is kept privately under a generated name, with its kind, size and a cleaned original name beside it. The job's salary range and type are copied at creation and never follow later job edits. `ApplyRequest` and `CvCheck` describe the input and the file check and are never stored.
