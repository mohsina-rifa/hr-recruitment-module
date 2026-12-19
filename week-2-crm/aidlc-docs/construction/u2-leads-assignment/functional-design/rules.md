# Business Rules: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `requirements.md` (FR1.1, FR1.2, FR5.1 to FR5.3, FR8.1, A2, NFR1, NFR7), `stories.md` (US2.1 to US2.4), `contract-summary.md` (sections 2, 3, 5, C2, C8, C9).

## Source of truth

```yaml
rules:
  - id: BR2.1
    statement: Only a manager creates a lead.
    category: authorization
    applies_to: Create lead
    trigger: Request to create a lead
    logic: IF the caller's role is MANAGER THEN continue; ELSE refuse before any field is read or any lead is saved.
    violation_behaviour: 403 with an error body that names the refusal and shows no stack trace (good or bad input alike); no lead is created.
    source: FR1.2; AC2.2.1, AC2.2.2, AC2.2.4, AC2.2.5
  - id: BR2.2
    statement: The screen does not offer lead creation to a salesperson.
    category: policy
    applies_to: Lead create screen and lead list screen
    trigger: A salesperson opens the lead screens
    logic: IF the signed-in role is SALESPERSON THEN the create form and its link are not shown. The server still refuses (BR2.1).
    violation_behaviour: Not applicable; the server check in BR2.1 is the rule.
    source: AC2.2.3
  - id: BR2.3
    statement: A lead has exactly one owner and the owner is required.
    category: validation
    applies_to: Lead.owner_id; request field assignee
    trigger: Create lead
    logic: IF assignee is missing THEN refuse; ELSE store exactly one owner; there is no field for a second owner.
    violation_behaviour: 422 naming the field assignee; no lead is saved.
    source: FR1.1; A2; AC2.1.1, AC2.1.2, AC2.1.3
  - id: BR2.4
    statement: The owner of a lead is an existing salesperson. A manager, an unknown user or a non-integer is refused as owner.
    category: validation
    applies_to: Create lead and reassign lead, field assignee
    trigger: Create lead; reassign lead
    logic: IF assignee is not the id of an existing user with role SALESPERSON THEN refuse.
    violation_behaviour: 422 naming the field assignee; nothing changes.
    source: FR5.3; AC2.3.4
  - id: BR2.5
    statement: The lead name is required and bounded.
    category: validation
    applies_to: Lead.name
    trigger: Create lead
    logic: IF name is missing, blank after trimming or longer than 200 characters THEN refuse. Bangla and English text is stored as entered.
    violation_behaviour: 422 naming the field name.
    source: NFR3; NFR8; AC2.1.3 (the 422 pattern)
  - id: BR2.6
    statement: Creating a lead writes a CREATED history event with the manager and the time, in the same transaction as the lead.
    category: policy
    applies_to: Create lead; LeadEvent
    trigger: A lead is created
    logic: IN ONE transaction save the lead and write a CREATED event (actor = the manager, detail = the owner). IF either fails THEN neither is saved.
    violation_behaviour: The whole request fails; no lead and no event remain.
    source: FR8.1; AC2.1.4
  - id: BR2.7
    statement: A lead shows its owner's name.
    category: policy
    applies_to: Lead detail and lead list
    trigger: A user views a lead
    logic: The lead is shown with the owner's full name beside the owner id. The name is added to the Lead response as a read-only field `owner_name`, taken from the owner's AppUser row (an additive field on the contract's Lead schema; it is not stored on the lead).
    violation_behaviour: Not applicable.
    source: AC2.1.5
  - id: BR2.8
    statement: Only a manager reassigns a lead.
    category: authorization
    applies_to: Reassign lead
    trigger: Request to reassign
    logic: IF the caller's role is MANAGER THEN continue; ELSE refuse. A manager reassigning a lead that does not exist gets 404.
    violation_behaviour: 403 for a salesperson; 404 for an unknown lead.
    source: FR5.3; contract-summary.md section 2
  - id: BR2.9
    statement: A lead cannot be reassigned to its current owner.
    category: validation
    applies_to: Reassign lead
    trigger: Request to reassign
    logic: IF assignee equals the lead's current owner THEN refuse. The current owner is read after the lead row is locked (BR2.11).
    violation_behaviour: 422 naming the field assignee; no event is written.
    source: FR5.3; AC2.3.2
  - id: BR2.10
    statement: A reassignment stores the new owner and records REASSIGNED (from, to) with the manager and the time, in the same transaction. A lead with no Planned follow-ups can be reassigned. In U2 the reassignment changes the lead only.
    category: constraint
    applies_to: Reassign lead; LeadEvent
    trigger: A valid reassignment
    logic: IN ONE transaction set owner_id to the new owner and write a REASSIGNED event (actor = the manager, detail = from and to). U3 changes this path to also move Planned follow-ups inside the same transaction (US3.8); U2 moves none.
    violation_behaviour: A refused request changes nothing and writes no event.
    source: FR5.3; A2; AC2.3.1, AC2.3.3
  - id: BR2.11
    statement: Two reassignments of the same lead at the same time are applied one after the other; the second sees the new owner.
    category: constraint
    applies_to: Reassign lead
    trigger: Concurrent reassign requests
    logic: AFTER the sign-in, role and existence checks and BEFORE the owner checks (BR2.9, BR2.4), lock the lead row by id (lock_lead, first in the lock order). The second request waits, then reads the new owner and applies BR2.9 and BR2.10 to it.
    violation_behaviour: Only one owner change is applied for a given starting owner; the second request is answered from the new state (for example 422 if the target is already the owner).
    source: NFR1; AC2.3.5; contract-summary.md C9
  - id: BR2.12
    statement: A salesperson sees only the leads they own; a manager sees all leads.
    category: authorization
    applies_to: Lead list
    trigger: A user opens the lead list
    logic: IF role is SALESPERSON THEN list leads where owner_id equals the caller; IF role is MANAGER THEN list all leads. A lead reassigned to a salesperson appears in that salesperson's list at once and leaves the previous owner's list at once.
    violation_behaviour: Not applicable; the list is filtered on the server.
    source: FR5.1; FR5.2; AC2.4.1, AC2.4.2, AC2.4.4, AC2.4.5
  - id: BR2.13
    statement: A salesperson who asks for another salesperson's lead is told it does not exist.
    category: authorization
    applies_to: Lead detail
    trigger: A salesperson opens a lead they do not own
    logic: IF role is SALESPERSON and the lead's owner is not the caller THEN refuse. A manager sees every lead.
    violation_behaviour: 404; the body does not reveal that the lead exists.
    source: FR5.1; AC2.4.3
  - id: BR2.14
    statement: The lead list is paged and has a stable order.
    category: constraint
    applies_to: Lead list
    trigger: A user requests the lead list
    logic: Return at most 50 leads per page ordered by id; page starts at 1. A page below 1 or not an integer is refused; a page past the last returns an empty results list.
    violation_behaviour: 422 naming page.
    source: NFR7; contract-summary.md section 5
```

## Rules summary

| Rule | Category | Short statement | Source |
|---|---|---|---|
| BR2.1 | authorization | Only a manager creates a lead (403 otherwise) | FR1.2 |
| BR2.2 | policy | The screen does not offer creation to a salesperson | AC2.2.3 |
| BR2.3 | validation | Exactly one owner, required (422 assignee) | FR1.1, A2 |
| BR2.4 | validation | Owner is an existing salesperson | FR5.3 |
| BR2.5 | validation | Name required, at most 200 characters | NFR3, NFR8 |
| BR2.6 | policy | Creation writes CREATED in the same transaction | FR8.1 |
| BR2.7 | policy | A lead shows its owner's name | AC2.1.5 |
| BR2.8 | authorization | Only a manager reassigns | FR5.3 |
| BR2.9 | validation | No reassignment to the current owner (422) | FR5.3 |
| BR2.10 | constraint | Reassignment stores the owner and writes REASSIGNED; lead only in U2 | FR5.3, A2 |
| BR2.11 | constraint | Lead row is locked first; the second request sees the new owner | NFR1 |
| BR2.12 | authorization | Salesperson sees own leads, manager sees all | FR5.1, FR5.2 |
| BR2.13 | authorization | Another salesperson's lead is 404 | FR5.1 |
| BR2.14 | constraint | Paged by 50, ordered by id | NFR7 |
