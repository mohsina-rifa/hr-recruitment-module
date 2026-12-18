# Project-Level Rules

> Project-specific specialisation and corrections. Loaded after `org.md` and
> `team.md` as strict-additive guidance.
> Populated by practices-discovery and the self-learning loop.
>
> Use sparingly: most teams don't need a project layer. Reach for it
> only when this specific project needs stable, durable guidance beyond the
> team practice (for example, package-specific release checks or an additional
> regression suite for a legacy component).

## Way of Working

<!-- Project-specific specialisation. Example: -->
<!-- This monorepo requires package-scoped branch names and a package owner -->
<!-- review in addition to the team's normal merge policy. -->
<!-- A project that merges into another branch than team.md names says so on its own line, read before team.md's: -->
<!-- - **Integration branch**: develop -->

## Walking Skeleton

<!-- Project-specific specialisation. Example: -->
<!-- The walking skeleton must exercise the legacy service adapter as well -->
<!-- as the new service boundary. -->

## Testing Posture

<!-- Project-specific specialisation. -->

## Guard Policy

<!-- Project-specific. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

<!-- Project-specific specialisation. -->

## Code Style

<!-- Project-specific specialisation. -->

## Tech Stack

<!-- Technology choices locked for this project. -->

## Decided

<!-- Decisions made in earlier stages that should not be re-asked. -->
<!-- Format: DECIDED: [decision] (Stage [slug], [date]) -->

## Scope Overrides

<!-- Custom scope rules for this project. -->

## Forbidden

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - NEVER [behavior] (affirmed [date]) -->
<!-- Example: - NEVER throw exceptions across service layer boundaries (affirmed 2026-05-17) -->

- NEVER list an AI tool as author or co-author of a commit. (affirmed 2026-12-11)

- NEVER let the AI run git commands; it only proposes commit messages. (affirmed 2026-12-11)

- NEVER commit secrets, passwords, keys or tokens. (affirmed 2026-12-11)

- NEVER commit AI tool folders, their skills or their settings, except the BMAD framework folder `_bmad/` (BMAD 4.44.3) and the `.bmad-core` symlink that points to it, which the assignment requires to be committed. (affirmed 2026-12-11)

- NEVER switch off a linter rule to hide a warning. (affirmed 2026-12-11)

- NEVER use a dependency with a known high or critical vulnerability. (affirmed 2026-12-11)

## Mandated

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - ALWAYS [behavior] (affirmed [date]) -->
<!-- Example: - ALWAYS use Result<T,E> for fallible operations in service layer (affirmed 2026-05-17) -->

- ALWAYS start every commit message with its type: `feat`, `fix`, `refactor`, `docs`, `test` or `chore`. (affirmed 2026-12-11)

- ALWAYS give every acceptance criterion and every edge case at least one test, named after it. (affirmed 2026-12-11)

- ALWAYS commit `.env.example` and the dependency lock file, and never commit `.env`. (affirmed 2026-12-11)

- ALWAYS put a `.dockerignore` covering `.git` and `.env` beside each Dockerfile. (affirmed 2026-12-11)

- ALWAYS have the appropriate BMAD agent create each business document, in the assignment's order: requirements, BRD, PRD, SRS, personas, epics, user stories with acceptance criteria, QA checkpoints, each naming its agent on a `BMAD agent:` line. (affirmed 2026-12-11)

## Corrections

<!-- Project-specific corrections from human feedback. -->
<!-- Format: NEVER/ALWAYS [behavior] (learned [date]) -->
- Business documents are created by the appropriate BMad agent in the assignment's order (requirements, BRD, PRD, SRS, personas, epics, user stories, QA checkpoints); AI-DLC pauses before each document stage until the person activates that BMad agent. (learned 2026-12-11) <!-- cid:261211-recruitment-system:practices-discovery:568f7133a8ad1d0c726989ead288cb76b285179390af2877487e97f408d97fce -->
- The BMad framework folder _bmad/ (BMAD 4.44.3) is committed as the one exception to the AI tool folder exclusion; .bmad-core is a committed relative symlink to _bmad/ so BMAD's own .bmad-core paths keep working; never re-run the BMAD installer. (learned 2026-12-11; updated 2026-12-11 when the folder moved to _bmad/) <!-- cid:261211-recruitment-system:practices-discovery:293c0e3396c4eb89896417bd4e16fbd765124cde7b7415975e5075f5711be381 -->
