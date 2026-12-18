<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-11T10:52:59Z — treated the assignment hand-in rules as strong evidence and the org.md sections as suggested defaults; where they differ (local-only run vs staging deploy, small commits vs squash-merge) the assignment rule was drafted
- 2026-12-11T10:52:59Z — read the person's earlier "never touch git, only provide commit messages" instruction (CONTEXT.md Prompt 4) as a candidate hard rule, not yet affirmed
- 2026-12-11T10:58:18Z — integration: kept only the ten human-stated hard constraints in discovered-rules.md; dropped the 'one test command' candidate, which stays a team practice
- 2026-12-11T10:58:18Z — integration: resolved open questions; 80% API / 65% web confirmed as floors, no hosted CI (Q4 A), commit type spelled refactor

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-11T10:52:59Z — drafted no Bolt worktrees and no squash merge (org.md default) because it clashes with small commits and the person doing all git work; drafted "by direct push" instead of the org.md "by pull request" default for a solo learner
- 2026-12-11T10:58:18Z — integration: kept direct push to main with no Bolt worktrees or squash merges (Q1 A), replacing the org.md trunk-based squash-merge and pull-request defaults
- 2026-12-11T11:02:25Z — human correction at the gate (Request Changes): added the BMAD folder exception (`.bmad-core/`, BMAD 4.44.3) to the AI-tool-folder Forbidden rule, noting the unresolved `_bmad/` vs `.bmad-core/` mismatch recorded in the SRS
- 2026-12-11T11:02:25Z — human correction at the gate: added a Mandated rule that BMAD agents write each business document in the assignment's order with a `BMAD agent:` line, and Way of Working bullets that AI-DLC pauses before each document stage (Analyst before Requirements Analysis) until the person activates the agent; all other practices kept

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2026-12-11T10:52:59Z — kept test-after (org default) over ATDD although the assignment names tests after acceptance criteria; naming does not fix cadence, so the person chooses
- 2026-12-11T10:52:59Z — walking skeleton drafted off (classic scope default) while offering a thin first slice, which would prove docker compose and the test command early at the cost of one extra checkpoint
- 2026-12-11T10:58:18Z — integration: set Methodology to custom for Q3 C (scenario tests before code, unit tests after); neither atdd nor test-after alone fits the mixed cadence

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2026-12-11T10:52:59Z — are 80% API / 65% web coverage floors required or only the assignment's example; is a hosted CI workflow wanted
- 2026-12-11T10:52:59Z — commit type spelled "refractor" in dos_and_donts.md vs "refactor" in common-instructions.md; drafted refactor
