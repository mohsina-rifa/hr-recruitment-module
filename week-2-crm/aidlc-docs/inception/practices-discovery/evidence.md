# Evidence

## Inspected

- `aidlc/spaces/default/intents/261218-crm-sales-followups/aidlc-state.md`:
  greenfield project, scope `classic`, Standard depth, Test Strategy Standard,
  Sensors on, Learnings on, Summary Confirmation off, Plan Approval on,
  Collaborators off. Project context: CRM Project 2, Sales Follow-ups for Acme
  Tees (API, database, simple screen).
- Binding course guidance, read in full: `common-instructions.md` (the course
  rules for the BMAD documents, tests, code, Git and hand-in), `dos_and_donts.md`
  (the pass/fail do-s and don't-s) and `common-mistakes.md` (the Week 1 review of
  what went wrong and how to fix it). Applied where they fit this stage.
- Stage file `.claude/aidlc-common/stages/inception/practices-discovery.md`
  (Step 5 only).
- Git was not run. No git command was executed for this revision or the first draft.

## Revision 2 decisions (Request Changes, binding)

- **Way of Working**: work directly on `feature/week-2-crm`; small manual commits by
  the user with type prefixes; no per-Unit branches and no worktrees; the integration
  branch stays `feature/week-2-crm` with no "Changes reach main" line.
- **Testing**: test-after retained. Mandatory coverage and acceptance criteria:
  every criterion and edge case named in a test; unit tests for each business rule
  away from DB and network; API tests with good and bad input per endpoint; coverage
  report per part; per-part line-coverage thresholds of API 80% and web 65%, taken
  from the example in `common-instructions.md`, Test item 8; tests in their own
  folders with config and fixtures committed.
- **Coverage source**: the assignment gives no mandatory coverage floor beyond that
  example ("API 80%, web 65%"). The thresholds are not lowered to make a step pass.
- **Code item 3 figures**: the complexity (15 or less per function) and duplication
  (under 5%) figures in `common-instructions.md`, Code and Git item 3, are examples
  too, not gates. They are not recorded as rules.
- **BMAD documentation**: prescribed order (requirements, BRD, PRD, SRS, personas,
  epics, user stories with Given/When/Then, QA checkpoints); each document as `.md`
  with an Excel copy; `BMAD agent: <name>` in each business document; no template
  placeholder line left.
- **AI-DLC records**: answered question files, `aidlc-state.md` and `audit.md`
  kept current from the first prompt. `practices-discovery-questions.md` created in
  this stage folder with the four interview questions and their answers.
- **Build and run**: self-contained `make install`, `make test`, `make lint` and
  `make audit`; linters report no errors; dependency audit with no known high or
  critical vulnerabilities; lock file committed; `docker compose up` on a fresh
  clone with a Dockerfile and a `.dockerignore` beside each Dockerfile.
- **Git exclusions**: secrets, course materials, `CONTEXT.md` and AI working files
  excluded from Git. Required committed records: `_bmad/`, `aidlc-docs/`,
  `aidlc-state.md`, `audit.md`, answered question files.
- **Gitignore warning**: the team keeps the required records committed, and the root
  `.gitignore` is narrowed so that only the exclusions above remain. The root
  `.gitignore` edit is done by the orchestrator, not by this stage. This stage only
  records the requirement.
- **Deployment**: local execution only; no hosted deployment and no CI setup. This
  replaces the earlier deploy-on-merge intent. The earlier interview answer
  "Record as intent only" is superseded by this revision.
- **Preserved, unchanged**: integration branch `feature/week-2-crm`; test-after
  methodology; no walking skeleton; Code Style uses the project's own formatter and
  linter run locally.

## Interview decisions (authoritative, replace the proposals)

The four answered questions are recorded in `practices-discovery-questions.md`
beside this file.

- **Integration branch**: `feature/week-2-crm`.
- **Testing**: test-after over TDD.
- **Walking skeleton**: not selected.
- **Deployment**: superseded by Revision 2 (local execution only).

## Records location and mirroring

- The AI-DLC records live under `aidlc/spaces/default/intents/261218-crm-sales-followups/`.
- They are mirrored to `aidlc-docs/` at approval gates. The mirror is what the
  course checker reads, so the mirror must be refreshed at each gate.

## Open uncertainties

- **Stack is open.** The language and framework are not chosen. The formatter,
  linter, dependency audit tool and the Makefile targets' underlying commands
  cannot be named until the Architect's stage decides the stack. The requirements
  themselves (make targets, zero linter errors, no high or critical vulnerability,
  Docker build on a fresh clone) are fixed now.
- **Course folder names.** The folder names used (for example
  `aidlc-docs/inception/requirements/brd.md`) come from the course's example
  paths. They have not been checked against the starter folder on this machine.
- **BMAD agent names.** The names to write in `BMAD agent: <name>` lines are not
  yet known; they are filled in when each document is written.
- **Question file scope.** `practices-discovery-questions.md` records the four
  interview questions only. Any further AI-DLC question must be answered in its own
  `[Answer]` line when it is asked.
- **Audit and state.** This stage did not edit `aidlc-state.md` or `audit.md`
  directly. Their update is left to the engine and the orchestrator; this is flagged
  for the orchestrator to confirm.
- **Hosted deployment wording.** The earlier intent to deploy on merge is removed.
  If the person later wants a hosted target, a new decision is needed.
- **Detailed spec not accessible.** The detailed spec linked in the question paper
  is on another machine and is not accessible (recorded as a limitation in state).
