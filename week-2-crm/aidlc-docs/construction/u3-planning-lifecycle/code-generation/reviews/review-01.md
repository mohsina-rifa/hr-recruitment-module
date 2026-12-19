## Review

**Reviewer:** aidlc-architecture-reviewer-agent
**Iteration:** 1
**Verdict Dictated:** no
**Verdict:** READY

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | followups/migrations/0001 > followup_lock_terminal trigger | The terminal-row trigger compares status, scheduled_at, note, outcome, reason and owner_id on a Done or Cancelled row, but not lead_id or completed_at, so the database would accept a change to those two columns on a closed row. | Add lead_id and completed_at to the trigger comparison, or record in the migration why they are left open. | New |
| R-02 | Minor | followups/services.py > _lock_and_read | The follow-up is read once without a lock to find its lead, before the lead lock is taken. This is safe because lead_id never changes, but the code does not say so. | Add a short comment that lead_id is immutable, so the unlocked read is safe. | New |

### Summary

The code follows the approved lock order (lead, then Planned rows by ascending id), the 401, 403, 404, then 422 or 409 order, the 409 for closed rows, the atomic reassignment move with its savepoint and the Dhaka whole-minute rules. I found no test that always passes, but I read the code and grepped the tests for trivial assertions and skips; I did not run the test suite.
