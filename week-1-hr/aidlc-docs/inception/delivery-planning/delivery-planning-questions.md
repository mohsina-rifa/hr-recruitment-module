# Delivery Planning — Questions

BMAD agent: Product Owner (Sarah)

A Bolt is one build pass over a piece of the work that ends in something that runs. The answers below come from the approved Units (`unit-of-work.md`, `unit-of-work-dependency.md`), the affirmed team practices (`team-practices.md`, `team.md`) and the person's instructions. The Unit chain allows only one order, so no ranking is left to choose. The one open choice, the verification command, is asked separately at the gate.

## Strategic questions

### Question 1: What to build first
A. Follow the epic chain: foundation first, then public jobs, applying, pipeline, interviews and offers. The riskiest rules (opening limit, clashes, deadlines) are proven by the Unit that owns them.
B. Riskiest parts first
C. A thin end-to-end slice first (walking skeleton: the smallest piece that runs through every layer)
X. Other (please specify)

[Answer]: A. `team.md` Walking Skeleton says "no thin slice", and the Unit chain fixes the order.

### Question 2: Formal scoring (WSJF: Weighted Shortest Job First, value and urgency against size)
A. No scoring. The dependency chain allows only one order.
B. Score with WSJF
X. Other (please specify)

[Answer]: A

### Question 3: Bolt size
A. One Unit per Bolt (six Bolts)
B. Several Units per Bolt
C. Thin slices across Units
X. Other (please specify)

[Answer]: A. `team.md`: "built one by one in the order delivery planning sets".

### Question 4: Parallel Bolts
A. One after another (serial), in the main checkout, with no worktrees
B. In parallel
X. Other (please specify)

[Answer]: A. Solo work, and `team.md` Way of Working allows no per-Unit worktrees.

### Question 5: External dependencies
A. None. The project runs locally with PostgreSQL in Docker Compose, has no third-party services, and its libraries are pinned in the SRS.
X. Other (please specify)

[Answer]: A. SRS v1.1 and `team.md` Deployment.

### Question 6: Biggest worry
A. Concurrency and time rules: the opening limit under simultaneous sends and hires, interview clashes, and the Dhaka deadline and expiry cutoffs. Each is tackled by a P0 test first inside its Unit.
X. Other (please specify)

[Answer]: A. The P0 risks in `qa-checkpoints.md`.

## Per-Bolt answers

Per-Bolt answers (Units, walking-skeleton status, Definition of Done, what each Bolt proves, who builds it) are given in `bolt-plan.md` and `team-allocation.md`. No Bolt is a walking skeleton, and the AI developer agent (`aidlc-developer-agent`) builds every Bolt, because Team Formation was skipped in the classic scope. The person reviews and commits every line.
