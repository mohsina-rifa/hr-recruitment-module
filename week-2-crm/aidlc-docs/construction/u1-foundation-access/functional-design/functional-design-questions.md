# Functional Design Questions: U1 Foundation and access

BMAD agent: Architect (Winston)
Status: answered from the approved record (requirements.md, user-stories stories.md, components.md, contract-summary.md, unit-of-work.md). The person chose Continue automatically for the build pace, so these were not put to them one by one. Each answer names its source; any answer the person wants changed is a Request Changes at the gate.

## Question 1: How many roles may one user hold?

A. Exactly one role, Manager or Salesperson
B. Several roles
C. No role
X. Other (please specify)

[Answer]: A. Exactly one role, Manager or Salesperson. Source: requirements.md A1; US1.2 AC1.

## Question 2: What happens to a request that carries no credentials?

A. 401 Unauthorized on every protected route
B. Redirect to the login page only
C. 200 with an empty body
X. Other (please specify)

[Answer]: A. 401 Unauthorized on every protected route. Source: AC1.2.3; NFR2.

## Question 3: Which check comes first when a request fails more than one rule?

A. 401 (sign-in), then 403 (role), then 404 (ownership)
B. 404 before 403
C. 403 before 401
X. Other (please specify)

[Answer]: A. 401 (sign-in), then 403 (role), then 404 (ownership). Source: contract-summary.md section 2; architecture section 5; NFR2.

## Question 4: How is the Dhaka time core provided to later units?

A. A shared module (domain_shared) with no entity, used by U3 and U4
B. A copy inside each component
C. A database view
X. Other (please specify)

[Answer]: A. A shared module (domain_shared) with no entity, used by U3 and U4. Source: unit-of-work.md U1; contract-summary.md C9.

## Question 5: What is the seed data at first start?

A. One manager and several salespeople (users only), so the app can be tried at once
B. No seed data
C. Seed data created by hand through the screen
X. Other (please specify)

[Answer]: A. One manager and several salespeople (users only), so the app can be tried at once. Source: AC1.1.3; team.md Deployment (database seed on first start). Lead rows are seeded from U2 onward, not in U1.
