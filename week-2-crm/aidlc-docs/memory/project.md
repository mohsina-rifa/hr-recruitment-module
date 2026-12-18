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

- NEVER commit `.env`, a password, a key, a token or any other secret, and never leave one in the history. (affirmed 2026-12-18)

- NEVER commit course materials: the question paper, the brief or the session transcript. (affirmed 2026-12-18)

- NEVER commit `CONTEXT.md`. (affirmed 2026-12-18)

- NEVER commit AI tool folders, their skills or their settings (for example `.claude/`). (affirmed 2026-12-18)

- NEVER name an AI tool as co-author in any commit message or trailer. (affirmed 2026-12-18)

- NEVER commit or push from AI-DLC; the user makes every commit by hand. (affirmed 2026-12-18)

- NEVER create a branch per Unit, per Bolt or per feature, and never use Construction worktrees for this team. (affirmed 2026-12-18)

- NEVER deploy to a hosted environment; execution is local only. (affirmed 2026-12-18)

- NEVER set up CI pipelines in this intent. (affirmed 2026-12-18)

- NEVER lower the per-part coverage thresholds (API 80%, web 65%), skip a test or switch off a linter rule to make a step pass. (affirmed 2026-12-18)

- NEVER leave a template placeholder line in a business document. (affirmed 2026-12-18)

- NEVER leave an `[Answer]` line blank. (affirmed 2026-12-18)

- NEVER write a document that the course does not list. (affirmed 2026-12-18)

- NEVER add a test that always passes regardless of the implementation. (affirmed 2026-12-18)

## Mandated

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - ALWAYS [behavior] (affirmed [date]) -->
<!-- Example: - ALWAYS use Result<T,E> for fallible operations in service layer (affirmed 2026-05-17) -->

- ALWAYS commit `_bmad/` and `aidlc-docs/`. (affirmed 2026-12-18)

- ALWAYS commit `aidlc-state.md`, `audit.md` and every answered question file, kept current from the first prompt. (affirmed 2026-12-18)

- ALWAYS answer every AI-DLC question in its `[Answer]` line. (affirmed 2026-12-18)

- ALWAYS write each business document (requirements, BRD, PRD, SRS, personas, epics, user stories, QA checkpoints) as a `.md` file with an Excel copy in `aidlc-docs/`. (affirmed 2026-12-18)

- ALWAYS write the line `BMAD agent: <name>` in each business document, naming the BMAD agent that wrote it. (affirmed 2026-12-18)

- ALWAYS follow the BMAD documentation order: requirements, BRD, PRD, SRS, personas, epics, user stories with acceptance criteria, QA checkpoints. (affirmed 2026-12-18)

- ALWAYS write each user story with at least one acceptance criterion in Given / When / Then form. (affirmed 2026-12-18)

- ALWAYS remove every template placeholder line (text in angle brackets) before a document is handed in. (affirmed 2026-12-18)

- ALWAYS work directly on `feature/week-2-crm`. (affirmed 2026-12-18)

- ALWAYS make commits by hand in small steps, one logical change per commit. (affirmed 2026-12-18)

- ALWAYS start every commit message with its type: `feat`, `fix`, `refactor`, `docs`, `test` or `chore`. (affirmed 2026-12-18)

- ALWAYS commit `.env.example` with every setting and fake values only. (affirmed 2026-12-18)

- ALWAYS commit the dependency lock file. (affirmed 2026-12-18)

- ALWAYS give every acceptance criterion and every edge case at least one test, named after it. (affirmed 2026-12-18)

- ALWAYS call each API endpoint in an API test once with good input and once with bad input, and check the status code and the body. (affirmed 2026-12-18)

- ALWAYS keep unit tests away from the database and the network. (affirmed 2026-12-18)

- ALWAYS write a coverage report for each part when the test command runs. (affirmed 2026-12-18)

- ALWAYS keep the per-part line-coverage thresholds: API at least 80%, web at least 65%, as the assignment's example states (`common-instructions.md`, Test item 8), each measured and reported per part by the test command. (affirmed 2026-12-18)

- ALWAYS keep tests in their own folders, with their config, fixtures and test data committed. (affirmed 2026-12-18)

- ALWAYS write a test for every bug that is fixed. (affirmed 2026-12-18)

- ALWAYS run every test and the linters locally before handing work in. (affirmed 2026-12-18)

- ALWAYS provide root `Makefile` targets `install`, `test`, `lint` and `audit` that work on a fresh clone. (affirmed 2026-12-18)

- ALWAYS keep a Dockerfile beside each part that needs one, with a `.dockerignore` beside it covering `.git` and `.env`. (affirmed 2026-12-18)

- ALWAYS make `docker compose up` build and start every service on a fresh clone. (affirmed 2026-12-18)

- ALWAYS keep the starter's `.gitignore` in use, narrowed only to the excluded items listed under Forbidden. (affirmed 2026-12-18)

## Corrections

<!-- Project-specific corrections from human feedback. -->
<!-- Format: NEVER/ALWAYS [behavior] (learned [date]) -->
