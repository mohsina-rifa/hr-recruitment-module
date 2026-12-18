# Team-Level Rules

> This team's affirmed practices and corrections. Loaded after `org.md` as
> strict-additive guidance.
> Populated by the practices-discovery affirmation gate. Edit at the gate,
> not directly.

## Way of Working

We work on a single trunk, `main`, in one public GitHub repository. This is solo work by one learner, with no second reviewer, so changes go straight to `main` without pull requests.

- **Integration branch**: main
- **Changes reach main**: by direct push
- The person makes every commit and push. The AI writes the code and proposes a commit message for each step, but never runs git commands.
- AI-DLC writes Construction code in the main checkout. It creates no per-Unit (Bolt) worktrees or branches and makes no squash merges; the framework's trunk-based squash-merge default does not apply here.
- We commit in small typed steps, one logical change per commit. Each commit message starts with its type (`feat`, `fix`, `refactor`, `docs`, `test` or `chore`), for example `feat: close job post at Dhaka-time deadline`.
- No AI tool is listed as author or co-author of a commit.
- The person reads every line before committing it and must be able to explain it.
- AI tool folders, their skills and settings, `.env`, and the local assignment files stay out of git through `.gitignore`. The one exception is the BMAD framework folder: `_bmad/` (BMAD 4.44.3) is committed because the assignment requires the BMAD folder in the repository. BMAD's IDE command files under `.claude/commands/BMad/` are AI tool settings and stay out of git.
- BMAD 4.44.3 installs into `.bmad-core/` and names that path in its own files and commands. The framework lives in the real folder `_bmad/`, and `.bmad-core` is a committed relative symlink to `_bmad/`, so every BMAD path keeps working without copying or editing the framework. The BMAD installer is never re-run, because it would write to `.bmad-core`. This decision and its reason are recorded in the SRS.
- Business documents are written by the BMAD agents (Analyst, PM, UX Expert, Architect, PO) inside the AI-DLC stages, in the assignment's order: requirements, BRD, PRD, SRS, personas, epics, user stories with acceptance criteria, then QA checkpoints. Each document from requirements to user stories carries a `BMAD agent: <agent name>` line naming the agent that wrote it.
- The person activates the BMAD agent for each document themselves (for example the Analyst before Requirements Analysis), so AI-DLC pauses before each document stage until the person has done so.
- Only the last commit before the deadline counts, so `main` is kept working and pushable after every commit.

## Walking Skeleton

- **Thin end-to-end slice first**: no.
- We go straight to the planned Units, built one by one in the order delivery planning sets.
- The run setup (`docker compose up` or the stack's commands) and the one test command are proven as part of the first planned Unit rather than as a separate slice.

## Testing Posture

Tests are part of every Unit's deliverable, not an add-on.

- **Methodology**: custom
- **Methodology evidence**: the person chose Q3 C, which mixes cadences: acceptance-level scenarios are written before the code (acceptance-test-first), while unit tests are written after the code (test-after). Neither `atdd` nor `test-after` alone describes that, so the methodology is `custom`.
- **Ordering**: For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.
- Every acceptance criterion and every edge case has at least one test, and that test is named after it (for example `refuses an application at 00:00 Dhaka time on the day after the deadline date`).
- Unit tests cover every business rule and run away from the database and the network.
- API tests call every endpoint at least once with good input and once with bad input, and check both the status code and the response body.
- UI tests run the main flows in a real browser, live in their own folder (for example `e2e/`), and their config starts the app they test.
- Tests live in their own folders, with their config, fixtures and test data committed.
- One command (`make test` from a root `Makefile`, or the stack's own command) runs every test and writes a coverage report for each part.
- Coverage floors: API at least 80% line coverage, web at least 65% line coverage. These floors are never lowered to make a step pass.
- The QA checkpoints written during User Stories become the regression suite. Every bug fixed gets a test that would have caught it.
- The whole suite passes locally before every push.
- Test tooling is chosen with the tech stack at the architecture stage.

## Guard Policy

<!-- Affirmed by the team. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless project.md or the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

- The system runs locally only; there is no hosted environment and no staging or production deploy. The framework default (deploy on merge to staging, manual approval for production) does not apply.
- No hosted CI. The one test command, run locally before each push, is the quality gate, together with a clean lint run.
- The system starts with one command: `docker compose up` when Docker is used (the Dockerfile and compose file must build), otherwise the stack's usual commands, written in the README.
- Each Dockerfile has a `.dockerignore` beside it that excludes at least `.git` and `.env`.
- The database schema is created by migrations, and invented seed data is loaded so the app can be tried at once.
- Settings come from environment variables. `.env.example` lists every setting and is committed; `.env` is never committed.
- The release is the last commit on `main` before the deadline, checked on a fresh clone (`make install` and `make test`, or the stack's commands).
- Rollback is reverting to the previous working commit on `main`; because `main` stays pushable after every commit, the last good commit is always one step back.

## Code Style

- Formatter and linter are the stack's usual ones, configured in the repo, and chosen with the tech stack at the architecture stage.
- Zero linter errors. No linter rule is switched off to hide a warning; the code is fixed instead.
- Every function has cyclomatic complexity of 15 or less.
- Less than 5% of the code is duplicated: one shared piece instead of copies.
- No dead code or leftover debug lines.
- Comments explain why, not what.
- Naming follows the chosen language's own conventions.
- No dependency with a known high or critical security vulnerability; the lock file is committed.
- The REST API commits its OpenAPI document (named `openapi`, `swagger` or `api-docs`, `.yaml`, `.yml` or `.json`, at most four folders deep), kept matching every endpoint.
- No documents beyond the ones the assignment lists.
- Screens use real labels and one consistent style, are readable on a phone and usable with the keyboard; no filler text, random gradients or emoji used as icons.
## Forbidden

<!-- Team-specific forbidden patterns -->

## Mandated

<!-- Team-specific mandates -->

## Corrections

<!-- Self-learning loop appends here. -->
