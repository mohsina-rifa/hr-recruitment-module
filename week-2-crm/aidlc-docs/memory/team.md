# Team-Level Rules

> This team's affirmed practices and corrections. Loaded after `org.md` as
> strict-additive guidance.
> Populated by the practices-discovery affirmation gate. Edit at the gate,
> not directly.

## Way of Working

- **Integration branch**: `feature/week-2-crm`. This is the working branch and the
  integration branch. No "Changes reach main" line is recorded (approved decision).
- **Branches**: work directly on `feature/week-2-crm`. The team does not create a
  branch per Unit, per Bolt or per feature. No Construction worktrees are used.
- **Commits**: the user makes every commit by hand, in small steps, one logical
  change per commit. AI-DLC makes no commits and no pushes.
- **Commit message type**: every commit message starts with its type: `feat`,
  `fix`, `refactor`, `docs`, `test` or `chore`. Example: `feat: add follow-up call
  creation`.
- **Authorship**: the user is the author of every commit. No AI tool is named as
  co-author. The user reads every line before committing and must be able to
  explain it.
- **Excluded from Git**: secrets (`.env`, keys, tokens, passwords); course
  materials (the question paper, the brief, the session transcript); `CONTEXT.md`;
  AI working files (AI tool folders such as `.claude/`, skills folders, settings
  and caches). The shipped `.gitignore` covers these; it is kept, not replaced.
- **Required committed records**: `_bmad/` (BMAD agent folder) and `aidlc-docs/`
  (business documents and their Excel copies) are committed. The AI-DLC records
  `aidlc-state.md`, `audit.md` and the answered question files are committed.
  The `.gitignore` is narrowed so that only the items above are excluded.
- **BMAD documentation order**: the business documents are written in this order,
  before any code: requirements, BRD, PRD, SRS, personas, epics, user stories with
  acceptance criteria, QA checkpoints.
- **Document format**: each business document is kept as a `.md` file and as an
  Excel copy (`.xlsx`) in `aidlc-docs/`, in the course-named folders (the course
  starter's names are the reference; example: `aidlc-docs/inception/requirements/brd.md`
  with `brd.xlsx` beside it).
- **BMAD attribution**: each business document carries the line `BMAD agent: <name>`
  naming the BMAD agent that wrote it. No template placeholder line (for example a
  line in angle brackets) remains in any document. A blank answer counts as missing.
- **Design artifacts**: the architecture diagram and the ERD are Mermaid blocks or
  images in `aidlc-docs/inception/application-design/`, with a text fallback.
- **AI-DLC records**: every AI-DLC question is answered in its `[Answer]` line.
  `aidlc-state.md`, `audit.md` and the answered question files are kept current from
  the first prompt.
- **Documents**: no document beyond the ones the course lists is written.

## Walking Skeleton

- No walking skeleton; build features directly. The team chose not to build a thin
  end-to-end slice first and will implement the real features in place (approved
  decision, preserved).

## Testing Posture

- **Methodology**: test-after
- **Methodology evidence**: approved decision, preserved
- **Ordering**: implement each applicable testable layer (database, API, screen),
  then write and run that layer's tests before the next layer is treated as done.
- **Acceptance criteria and edge cases**: every acceptance criterion and every edge
  case has at least one test, and the test is named after the criterion or case
  (for example `rejects reassignment by a non-manager`).
- **Unit tests**: cover each business rule in the code, away from the database and
  the network (no real database and no real network calls in unit tests).
- **API tests**: call each endpoint once with good input and once with bad input,
  and check the status code and the response body (for example 201 for a valid
  create; 422 naming the bad field for an invalid one; 401, 403 or 404 where the
  rule applies).
- **UI tests**: the project has a simple screen, so the main flows (for example
  record a call, see it in Today) run in a real browser. They live in their own
  folder (for example `e2e/`), and their config starts the app they test.
- **Coverage thresholds** (per part, from the assignment's example in
  `common-instructions.md`, Test item 8): API at least 80% line coverage; web at
  least 65% line coverage. Each is measured and reported per part by the test
  command. The thresholds are not lowered to make a step pass.
- **Coverage report**: the test command writes a coverage report for each part
  (API, web, and e2e where it measures coverage).
- **Test folders**: tests are kept in their own folders (for example `tests/unit`,
  `tests/api`, `e2e/`), with their config, fixtures and test data committed.
- **Regression**: the full test command runs every test and is run before each push.
  Every bug fixed gets a test that would have caught it. The existing suite stays green.
- **Hand-in gate**: every test passes and the linter reports no errors before work is
  handed in. No test that always passes (for example `assert True`) counts as a test.

## Guard Policy

<!-- Affirmed by the team. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless project.md or the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

- **Local execution only.** No hosted deployment, no staging environment, no
  production environment and no CI pipeline setup. This replaces the earlier
  intent to deploy on merge to staging with manual production approval.
- **One-command run**: `docker compose up` builds and starts every service (API,
  database, web) on a fresh clone. Each service has a Dockerfile, and a `.dockerignore`
  sits beside each Dockerfile and covers `.git` and `.env`. Services wait for the
  database through health checks.
- **Database**: schema created by migrations; seed data loaded on first start so the
  app can be tried at once.

## Code Style

- **Formatter and linter**: the project's own formatter and linter configuration,
  run locally. Linters report no errors. A linter rule is never switched off to hide
  a warning; the code is fixed instead. The specific tools are chosen when the stack
  is decided at the Architect's stage; the requirement itself is fixed here.
- **Naming**: language idioms. No project-wide rename rule.
- **Self-contained commands**: a root `Makefile` provides `make install`, `make test`,
  `make lint` and `make audit`. On a fresh clone they work with no hand-started
  database, no hand-made `.env` (the Makefile copies `.env.example`) and no
  pre-installed tool beyond the documented prerequisites.
- **Dependency audit**: `make audit` reports no known high or critical vulnerable
  packages. The lock file is committed.
- **Plain code**: short functions; one shared piece instead of copies; no dead code
  and no debug lines; comments only for why.
- **Errors and input**: the server checks every input and returns a clear error
  (422 naming the bad fields, 401, 403, 404 or 409). Never a crash or a stack trace.
- **Secrets and logs**: no secret in code. Logs never hold passwords, tokens or
  personal data.
- **Time**: times are stored in UTC and shown in Dhaka time (UTC+6).
## Forbidden

<!-- Team-specific forbidden patterns -->

## Mandated

<!-- Team-specific mandates -->

## Corrections

<!-- Self-learning loop appends here. -->
