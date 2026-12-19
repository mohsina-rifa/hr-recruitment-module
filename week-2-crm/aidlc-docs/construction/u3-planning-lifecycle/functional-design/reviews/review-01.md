## Review

**Reviewer:** aidlc-architecture-reviewer-agent
**Iteration:** 1
**Verdict Dictated:** no
**Verdict:** READY

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u3-planning-lifecycle/functional-design/functional-spec.md > section 5 (reschedule) steps 2 and 4 | BR3.9 re-reads the status under the lock, and a 409 for a non-Planned follow-up comes before the 422 time check. The reschedule workflow checks "PLANNED (409 otherwise)" in step 2, before any lock, and puts the 422 time check in step 3, before the lock in step 4. Step 4 never re-reads the status. A developer could follow the spec and leave a race with a concurrent Done or cancel. | Make step 4 of section 5 state that the status is re-read under the lock (409 if not PLANNED) before the new time is checked, as BR3.9 and BR3.10 say. Keep the early check as a fast path only. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u3-planning-lifecycle/functional-design/rules.md > BR3.8 and traceability.json > AC3.5.3 | AC3.5.3 says a Cancelled follow-up is no longer listed as Overdue, Today or Upcoming. That is a worklist view owned by U4. It is mapped to BR3.8, but BR3.8 only sets the status to CANCELLED and its source line lists AC3.5.1, AC3.5.2 and AC3.5.4. The mapping holds only through the status change. | Add AC3.5.3 to the BR3.8 source line. Add a note that the worklist exclusion is built in U4 from the CANCELLED status and that U3 only guarantees the status. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u3-planning-lifecycle/functional-design/functional-spec.md > section 4 steps 3 and 5 | Step 3 locks the lead row and the follow-up row, then step 5 says "lock the lead row, lock the follow-up row" again inside the transaction. The lock sequence is stated twice, so it is unclear whether one transaction or two is meant. The 422 check also sits between the re-read and the transaction. | State that steps 3 to 5 run in one transaction with a single lock acquisition. Put the 409 check (status re-read under the lock) before the 422 field check, as BR3.7 and BR3.8 do. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual cross-check of traceability.json against stories.md | PASS: all 45 AC3.1.1 to AC3.9.5 are listed, each mapped to an existing BR | Coverage is complete. The AC3.5.3 mapping is weak (see Minor finding above). |
| Lock order check (BR3.5, BR3.12, spec section 6) | PASS | The reassignment locks the lead row first, then the moving PLANNED rows and the receiving owner's PLANNED rows together in ascending id (`lock_planned`). The partial unique index is the final guard. |
| Status re-read under the lock (BR3.7, BR3.8, BR3.9, BR3.10) | PASS in rules.md; partial in the spec for reschedule | See the first Minor finding. |

### Summary

The design is implementable. BR3.12 and spec section 6 lock both owners' PLANNED rows in ascending id order after the lead row. Done, cancel and reschedule re-read the status under the lock in the rules, and every AC3.x.y is covered. The three Minor findings are wording gaps between the spec and the rules and do not block READY.
