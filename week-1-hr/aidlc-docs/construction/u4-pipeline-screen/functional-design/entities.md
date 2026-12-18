# Entities — u4-pipeline-screen

BMAD agent: Architect (Winston)

U4 adds one stored entity, `PipelineEvent`, owned by Applications. It starts changing U3's `Application` (`step`, `rejected_from`, `version`). It reads U1's `Job` and `User`. Three derived views, never stored, describe a move request, the allowed moves and the step counts. Sources: `unit-of-work.md` (U4), `stories.md` (US4.1–US4.9, plus AC2.4.5, AC3.2.2 and AC3.2.3 carried from U2 and U3), `requirements.md` (FR4.1–FR4.11, FR7.3, NFR2, NFR5, NFR7, NFR8, NFR11, NFR14), `components.md` (Applications, RecruiterScreen), `contract-summary.md` (C1, C6, C7, C8, C9) and the answers in `functional-design-questions.md` (all A).

```yaml
entities:
  - name: Application
    owner: Applications
    description: "Created by U3 at step applied. U4 changes only step, rejected_from and version, and only through PipelineService.move."
    attributes:
      - {name: step, type: enum, required: true, allowed: [applied, screening, interview, offer, hired, rejected, withdrawn], constraints: "changed only by a move; hired and withdrawn are final"}
      - {name: rejected_from, type: enum, required: false, allowed: [applied, screening, interview, offer], constraints: "set to the step the applicant was rejected from when moved to rejected; cleared (empty) when the rejection is undone; empty at every other step"}
      - {name: version, type: integer, required: true, min: 1, constraints: "goes up by exactly 1 with every successful move; a move must send the current value"}
    entity_constraints:
      - "rejected_from is non-empty exactly when step = rejected"
      - "one_application_per_person (from U3) still holds at every step, so a Rejected or Withdrawn person cannot apply to the same job again"
    relationships:
      - {to: Job, cardinality: "many-to-one", direction: "Application belongs to one Job"}
      - {to: PipelineEvent, cardinality: "one-to-many", direction: "Application has its moves in order"}
  - name: PipelineEvent
    owner: Applications
    description: "One recorded move. Written in the same transaction as the move; never edited or deleted."
    attributes:
      - {name: id, type: integer, required: true, unique: true}
      - {name: application, type: reference, required: true, references: Application}
      - {name: actor, type: reference, required: true, references: User, constraints: "the recruiter who made the move"}
      - {name: from_step, type: enum, required: true, allowed: [applied, screening, interview, offer, rejected]}
      - {name: to_step, type: enum, required: true, allowed: [applied, screening, interview, offer, hired, rejected, withdrawn]}
      - {name: reason, type: string, required: false, max: 500, constraints: "NFC-normalised and trimmed; empty when none was given; Bangla and English kept unchanged; length in Unicode characters"}
      - {name: created_at, type: datetime, required: true, constraints: "UTC, the now passed to move; shown in Dhaka time"}
    entity_constraints:
      - "from_step <> to_step"
      - "append only: saving an existing event again, or deleting one, is refused by the model and by a database trigger, and no endpoint updates or deletes one"
    relationships:
      - {to: Application, cardinality: "many-to-one", direction: "PipelineEvent belongs to one Application"}
      - {to: User, cardinality: "many-to-one", direction: "PipelineEvent is made by one User"}
  - name: MoveRequest
    owner: Applications
    description: "What the recruiter sends to move an applicant; never stored as such."
    attributes:
      - {name: to_step, type: enum, required: true, allowed: [applied, screening, interview, offer, hired, rejected, withdrawn]}
      - {name: reason, type: string, required: false, max: 500}
      - {name: version, type: integer, required: true, min: 1}
      - {name: csrf_token, type: string, required: true}
  - name: AllowedMoves
    owner: Applications
    description: "The pure result of allowed_moves(step, rejected_from); never stored. Each entry carries the target step and the kind of move."
    attributes:
      - {name: to_step, type: enum, required: true, allowed: [applied, screening, interview, offer, hired, rejected, withdrawn]}
      - {name: kind, type: enum, required: true, allowed: [forward, back, reject, withdraw, undo_reject]}
      - {name: reason_required, type: boolean, required: true, constraints: "true for back, withdraw and undo_reject; false for forward and reject"}
  - name: StepCounts
    owner: Applications
    description: "How many applicants each step holds, for the job filter only (Q3 A); never stored."
    attributes:
      - {name: counts, type: map, required: true, constraints: "one entry for each of the seven steps, 0 when empty"}
      - {name: total, type: integer, required: true, constraints: "the sum of counts"}
```

**Summary.**
- `PipelineEvent` is the only new table. It records each move: who made it, when, the step before and after, and the reason. It is append-only in the model, in the database (a trigger refuses UPDATE and DELETE) and at the API.
- `Application` gains behaviour, not columns. A move changes `step`, increases `version` by one, and sets `rejected_from` on a rejection or clears it when the rejection is undone.
- Three derived views are never stored:
  - `MoveRequest` is what the move dialog sends.
  - `AllowedMoves` is what the screen offers and what a refused move returns.
  - `StepCounts` is what the applicants panel shows above the list.
