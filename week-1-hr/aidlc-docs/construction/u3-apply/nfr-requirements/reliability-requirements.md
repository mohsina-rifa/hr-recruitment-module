# Reliability Requirements — u3-apply

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U3's `functional-spec.md` and `rules.md`, `contract-summary.md` and the approved SRS v1.1. Only what U3 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR2.3 | Apply uses the same open rule as the public pages: refused from exactly 18:00 UTC on the deadline date D; `now` is passed into `ApplyService.apply` | AC2.4.1, AC2.4.2 apply tests at 17:59:59 and 18:00:00 UTC |
| NFR12.8 | A CV file is kept only with a committed application; any refusal or error after the file is written deletes it in the same failure path; a process crash before commit can leave an unreferenced file, which no URL reaches and no row names (accepted; a later sweep may remove it) | AC3.2.6, plus a test for a closed-job refusal and a forced database error |
| NFR12.9 | The salary range and type snapshot never change after creation, whatever later happens to the job | AC3.1.2, AC3.1.3 |
| NFR12.10 | The seed adds invented applications at step applied through `ApplyService` only when no application exists; when any exists it adds, changes and deletes nothing (BR6.1) | Seed tests: first run, second run, database with existing applications |
| NFR11.4 | An apply error never loses the typed name and email, with or without JavaScript; the page answers with the error's own status code | AC3.4.3, AC3.4.4 |
