# Entities — u5-interviews

BMAD agent: Architect (Winston)

U5 adds one stored entity, `Interview`, owned by Interviews. It reads U3's `Application` (its `step` and `email_key`) and U1's `User` (its `role`). It writes `AuditEntry` (U1) for every schedule, reschedule, cancel and complete. Two derived views, never stored, describe a schedule request and a completion request.

Sources:
- `unit-of-work.md` (U5);
- `stories.md`: US5.1–US5.6, plus AC4.3.6, AC4.4.2 and AC4.6.5 carried from U4;
- `requirements.md`: FR4.4, FR4.11, FR5.1–FR5.6, FR7.3, NFR2, NFR3, NFR7, NFR8, NFR11, NFR14;
- `components.md`: Interviews, Applications, RecruiterScreen;
- `contract-summary.md`: C1 and C7;
- the SRS Interview table;
- the answers in `functional-design-questions.md` (all A).

```yaml
entities:
  - name: Interview
    owner: Interviews
    description: "One interview for an application with one interviewer. Scheduled, rescheduled and cancelled by a recruiter; completed by its interviewer."
    attributes:
      - {name: id, type: integer, required: true, unique: true}
      - {name: application, type: reference, required: true, references: Application, constraints: "the application must be at step interview when the interview is scheduled or rescheduled"}
      - {name: interviewer, type: reference, required: true, references: User, constraints: "a User whose role is interviewer"}
      - {name: applicant_key, type: string, required: true, constraints: "the application's email_key (trimmed, lower-cased email), copied when scheduled, so the same person is matched across jobs"}
      - {name: starts_at, type: datetime, required: true, constraints: "UTC; entered as Dhaka time (UTC+6)"}
      - {name: ends_at, type: datetime, required: true, constraints: "UTC; entered as Dhaka time; after starts_at; the end instant is not part of the interview (half-open)"}
      - {name: status, type: enum, required: true, allowed: [scheduled, completed, cancelled], default: scheduled}
      - {name: note, type: string, required: false, max: 1000, constraints: "written by the interviewer when completing; required then (Q4 A); NFC-normalised and trimmed; empty until completed"}
      - {name: cancel_reason, type: string, required: false, max: 500, constraints: "optional; NFC-normalised and trimmed; empty when none was given"}
      - {name: completed_at, type: datetime, required: false, constraints: "UTC; set when completed"}
      - {name: cancelled_at, type: datetime, required: false, constraints: "UTC; set when cancelled"}
      - {name: created_at, type: datetime, required: true, constraints: "UTC"}
    entity_constraints:
      - "ends_at > starts_at"
      - "no_interviewer_clash: no two interviews with status scheduled or completed for the same interviewer have overlapping [starts_at, ends_at)"
      - "no_applicant_clash: no two interviews with status scheduled or completed for the same applicant_key have overlapping [starts_at, ends_at)"
      - "completed_at is set exactly when status = completed; cancelled_at is set exactly when status = cancelled"
      - "completed and cancelled are final"
      - "never deleted: foreign keys protect it, and no endpoint deletes one"
    relationships:
      - {to: Application, cardinality: "many-to-one", direction: "Interview belongs to one Application; an Application has many Interviews"}
      - {to: User, cardinality: "many-to-one", direction: "Interview has one interviewer User; an interviewer has many Interviews"}
  - name: ScheduleRequest
    owner: Interviews
    description: "What the recruiter sends to schedule or reschedule; never stored as such. A reschedule may send only the fields it changes."
    attributes:
      - {name: application, type: reference, required: true, references: Application, constraints: "schedule only; a reschedule never changes the application"}
      - {name: interviewer, type: reference, required: true, references: User, constraints: "required to schedule; optional in a reschedule"}
      - {name: starts_at, type: datetime, required: true, constraints: "ISO 8601 with offset, entered in Dhaka time; required to schedule; optional in a reschedule"}
      - {name: ends_at, type: datetime, required: true, constraints: "required to schedule; optional in a reschedule. A reschedule merges the sent fields over the stored ones before any check (BR3.5)"}
  - name: CompleteRequest
    owner: Interviews
    description: "What the interviewer sends to mark an interview completed; never stored as such."
    attributes:
      - {name: note, type: string, required: true, max: 1000, constraints: "not empty after trimming"}
```

## Summary

- **`Interview`** is the only new table. Two database exclusion constraints stop clashes, one per interviewer and one per applicant (the normalised email across jobs). They count only Scheduled and Completed interviews, so a cancelled interview frees its slot.
- The Friday and Saturday rule is a calendar rule. It is checked in the service in Dhaka time, not in the database.
- **`Application`** is read for its `step` (it must be Interview) and its `email_key`. U5 does not change its fields. The pipeline still owns every move.
- **`AuditEntry`** (U1) gets one entry each time an interview is scheduled, rescheduled, cancelled (with its reason, when one is given) or completed.
