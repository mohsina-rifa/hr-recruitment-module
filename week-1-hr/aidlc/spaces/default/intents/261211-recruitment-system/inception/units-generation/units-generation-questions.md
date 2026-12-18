# Units Generation — Questions

BMAD agent: Architect (Winston)

The person directed on 2026-12-15 that Units follow the six approved epics and 39 user stories. The deployment model and the team's way of working are already approved in the SRS v1.1 and `team.md`. Each question records that answer instead of asking it again.

### Question 1: Unit boundary strategy
How should the work be split into Units?

A. One Unit per approved epic (six Units), each building the stories of its epic across the components they touch
B. One Unit per domain-design component (eight Units)
C. By technical layer
X. Other (please specify)

[Answer]: A — the person's instruction ("using the six approved epics and 39 user stories")

### Question 2: Unit granularity
How large should each Unit be?

A. Coarse: one epic each, 4 to 10 stories
B. Fine: one story each
X. Other (please specify)

[Answer]: A — follows from Question 1

### Question 3: Dependency structure
May independent Units be built in parallel?

A. Strict epic order: each Unit depends on the previous one, because each epic's tests need the data the earlier epics create (Deferred Test Dependencies in `stories.md`)
B. Allow parallel Units where no data dependency exists
X. Other (please specify)

[Answer]: A — `stories.md` states stories are built in epic order; the team builds Units one by one in order (`team.md`, Walking Skeleton)

### Question 4: Integration between Units
How do Units integrate?

A. In-process service and selector calls inside one Django project and one PostgreSQL database, with function-level cross-area imports (ADR-002)
B. Network APIs between separately deployed services
X. Other (please specify)

[Answer]: A — approved in SRS v1.1 and ADR-002

### Question 5: Deployment model
How are Units deployed?

A. One Django monolith started by `docker compose up`; every Unit adds to the same deployable
B. Independent deploys per Unit
X. Other (please specify)

[Answer]: A — approved in SRS v1.1; `team.md` Deployment (local only)
