# Functional Design Questions: U2 Leads and assignment

BMAD agent: Architect (Winston)
Status: answered from the approved record (requirements.md, stories.md, components.md, contract-summary.md, unit-of-work.md). The person chose Continue automatically through ordinary design checkpoints, so these were not put to them one by one. Each answer names its source; any answer the person wants changed is a Request Changes at the gate.

## Question 1: Who may be the owner of a lead?

A. Exactly one Salesperson; a Manager is refused as owner
B. Any user
C. A lead may have no owner
X. Other (please specify)

[Answer]: A. Exactly one Salesperson; a Manager is refused as owner. Source: FR1.1, FR5.3, A2; AC2.1.2, AC2.1.3, AC2.3.4.

## Question 2: What does the reassignment do with Planned follow-ups in U2?

A. Nothing: U2 reassigns the lead only; U3 adds the move of Planned follow-ups inside the same transaction
B. U2 moves them too
C. U2 refuses to reassign a lead that has Planned follow-ups
X. Other (please specify)

[Answer]: A. U2 reassigns the lead only; U3 changes the reassignment path to call FollowUps inside its transaction. Source: unit-of-work.md U2 and U3; stories.md US2.3 (lead path only), US3.8.

## Question 3: How are two reassignments of the same lead at the same time handled?

A. The lead row is locked first; only one change is applied and the second request sees the new owner
B. Both are applied; the last one wins
C. The second request is refused with a server error
X. Other (please specify)

[Answer]: A. The lead row is locked first (shared lock helper `lock_lead`); the second request sees the new owner. Source: NFR1; AC2.3.5; contract-summary.md C9.

## Question 4: Which events does U2 write to the lead history?

A. CREATED when a lead is created and REASSIGNED (from, to) when it is reassigned, in the same transaction as the change; a refused request writes none
B. Every request, including refused ones
C. No events until U5
X. Other (please specify)

[Answer]: A. CREATED and REASSIGNED, each with actor and time, inside the caller's transaction; a refused reassignment writes no event. Source: FR8.1; AC2.1.4, AC2.3.1; contract-summary.md C8. The database rule that refuses update and delete of events is built in U5 (FR8.2).

## Question 5: What does the lead list show, and how is it ordered?

A. A salesperson sees only the leads they own, a manager sees all; paged by 50, ordered by id
B. Everyone sees all leads
C. A salesperson sees leads they own plus unowned leads
X. Other (please specify)

[Answer]: A. A salesperson sees only own leads, a manager sees all; paged by 50, ordered by id (the stable order for leads). Source: FR5.1, FR5.2, NFR7; AC2.4.1 to AC2.4.5; contract-summary.md section 5.

## Question 6: What does a salesperson get on another salesperson's lead, and on creating a lead?

A. 404 for another salesperson's lead; 403 for create and reassign by a salesperson
B. 403 for both
C. 200 with an empty body
X. Other (please specify)

[Answer]: A. 404 for another salesperson's lead (hides its existence); 403 for create or reassign by a salesperson; the check order is 401, 403, 404. Source: FR1.2, FR5.1; AC2.2.1, AC2.4.3; contract-summary.md section 2.

## Question 7: What is seeded for U2?

A. One manager and three salespeople already exist from U1; U2 adds a small set of sample leads so the list can be tried at once
B. No leads
C. Leads created only by hand
X. Other (please specify)

[Answer]: A. Users exist from U1; U2 adds a few sample leads owned by the seed salespeople, loaded on first start and safe to run again. Source: U1 question 5 (lead rows are seeded from U2 onward); team.md Deployment (seed data loaded on first start).
