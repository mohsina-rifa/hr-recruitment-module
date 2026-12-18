# Practices Discovery Evidence

Greenfield project. The lead (`aidlc-pipeline-deploy-agent`) worked alone: collaborators are off in the `classic` scope, so no support reviews ran and no contribution files exist. The lead drafted (Step 2), the person answered the five-question interview (Step 4), and the lead integrated the answers (Step 5).

## What was inspected

| Source | What it gave | Weight |
|---|---|---|
| `aidlc/spaces/default/memory/org.md` (Way of Working, Walking Skeleton, Testing Posture, Deployment, Code Style) | Framework defaults: trunk-based on `main`, squash-merge per Bolt, changes by pull request; test-after; deploy on merge to staging; defer code style to the stack's linter. | Suggested defaults only, not team facts |
| `aidlc/spaces/default/memory/team.md`, `project.md` | Empty headings: no affirmed practices, so this is a first run, not a re-run. | Baseline: none |
| `aidlc/spaces/default/intents/261211-recruitment-system/aidlc-state.md` | Greenfield, scope `classic`, depth Standard, test strategy Standard, Construction unit-major and serial, CI pipeline (3.7) and all Operation stages skipped. | Fact |
| `.claude/scopes/aidlc-classic.md` | `skeleton: off`; collaborators off; reviews advisory. | Fact (scope default) |
| `common-instructions.md` (assignment, local, git-ignored) | Hand-in rules for Git, tests, coverage, linting, complexity, duplication, secrets, Docker, dependencies, README, OpenAPI. | Strong evidence, confirmed in the interview |
| `dos_and_donts.md` (assignment, local, git-ignored) | Pass/fail rules: typed commit messages, every rule and edge case tested, linters clean, `.dockerignore`, no secrets, no AI co-author, no AI tool folders committed. | Strong evidence, confirmed in the interview |
| `hr-question-paper-project.md` (assignment, local, git-ignored) | Project 2 brief: REST API with a database, public job pages, one recruiter screen; "You decide" items go in the SRS. | Scope context only |
| `CONTEXT.md` (person's prompt log, local, git-ignored) | Person's own earlier instructions: never commit, push or touch git, only provide commit messages; stack not decided until architecture; records synced into `aidlc-docs/` at each approval gate. | Human-stated; restated as a binding rule in this session |
| Git state of the workspace | Repository initialised on `main`, no commits yet; no CI configuration, no Dockerfile, no linter or formatter config, no source code. | Fact |
| `.claude/knowledge/aidlc-pipeline-deploy-agent/branching-strategies.md` | Trunk-based worktree mapping (create from `main`, squash-merge to `main`), which the team's direct-push choice replaces. | Framework reference |

## Interview decisions

| Question | Answer | Effect on the practices |
|---|---|---|
| Q1 Way of working | A: push straight to `main` in small typed commits; AI-DLC writes code in the main checkout, with no per-Unit branches or squash merges; the person makes every commit and push. | `Integration branch: main`, `Changes reach main: by direct push`. No Bolt worktrees, no squash merges; the AI proposes commit messages only. |
| Q2 Thin end-to-end slice first | A: no; go straight to the planned Units. | `Thin end-to-end slice first: no`, matching the `classic` scope's `skeleton: off`. |
| Q3 Testing | C: each acceptance criterion written as a runnable scenario first, then the code, then unit tests after the code; coverage floors API 80%, web 65%. | `Methodology: custom` (acceptance-test-first mixed with test-after unit tests), with an explicit Ordering sentence. The person confirmed 80% / 65% as floors. |
| Q4 Running and releasing | A: local run only (`docker compose up` or the stack's commands); the one test command, run locally before each push, is the quality gate; no hosted CI. | Framework staging/production deploy default replaced by local run; no CI workflow. |
| Q5 Code style | A: zero linter errors, no rule switched off to hide a warning, function complexity 15 or less, under 5% duplication, comments only for why, no packages with known high or critical vulnerabilities. | Limits recorded in Code Style; the two yes/no limits also kept as hard rules. |

## Hard constraints

The person stated these in this session as binding instructions and affirmed the matching assignment rules; they are the only rules in `discovered-rules.md`:

- Mandated: typed commit messages (`feat`/`fix`/`refactor`/`docs`/`test`/`chore`); every acceptance criterion and edge case has a test named after it; `.env.example` and the lock file committed, `.env` never; a `.dockerignore` covering `.git` and `.env` beside each Dockerfile.
- Forbidden: an AI tool as commit author or co-author; the AI running git commands; committing secrets, passwords, keys or tokens; committing AI tool folders, skills or settings; switching off a linter rule to hide a warning; a dependency with a known high or critical vulnerability.
- Added in Revision 1 (see below): the BMAD folder exception to the AI-tool-folder rule, and the Mandated rule that BMAD agents write the business documents in the assignment's order.

Dropped from the draft candidates because the person did not state them as hard constraints: "ALWAYS keep one command that runs every test and writes a coverage report for each part". It remains a team practice in `team-practices.md` under Testing Posture.

## What was inferred

- **Way of Working**: the person's answer and their no-git rule together mean AI-DLC's Construction worktree dispatches (create, merge, discard) do not run; code is written in the main checkout and the person commits it.
- **Testing Posture**: Q3 C is acceptance-test-first at the scenario level and test-after at the unit level, so `custom` is the only accurate methodology value.
- **Deployment**: rollback for a local-only release is reverting to the previous working commit on `main`; recorded as a practice, not a hard rule.

## Remaining uncertainty

- The commit type list in `dos_and_donts.md` spells `refractor`; `common-instructions.md` spells `refactor`. The rule uses `refactor`, which the person's own stated rule also uses; the `refractor` spelling is treated as a typo in the assignment file.
- Coverage figures: the assignment shows API 80% and web 65% as an example; the person confirmed them as the floors for this project in Q3, so they are binding floors here.
- This session's tool environment attaches a `Co-Authored-By` trailer to AI-made commits by default. The person's rule forbids an AI co-author and the AI makes no commits, so no such trailer is ever written.
- The paper expects records under `aidlc-docs/` while AI-DLC writes them under `aidlc/spaces/default/intents/`. The person already chose to sync records into `aidlc-docs/` at each gate; this is a documentation-placement matter, not a team practice, and is left out of the practices.
- With no hosted CI, nothing outside the person's own machine enforces the lint and test gate; it depends on running the one test command before each push.
- Formatter, linter, test and coverage tools are not yet named; they are chosen with the tech stack at the architecture stage.

## Revision 1

At the affirmation gate the person chose Request Changes, with this feedback (verbatim):

> Add the mandatory BMad folder exception to the AI tool exclusion rule, noting the unresolved _bmad/ versus .bmad-core/ compatibility issue.
> All business documents must be created by the appropriate BMad agents in the assignment's prescribed order.
> After Practices Discovery approval, pause before Requirements Analysis so I can manually activate the BMad Analyst.
> Preserve all other agreed practices.

What changed:

- `discovered-rules.md`, Forbidden: the AI-tool-folder rule now carries the exception for the BMAD framework folder (`.bmad-core/`, BMAD 4.44.3), which the assignment requires to be committed.
- `discovered-rules.md`, Mandated: new rule that the appropriate BMAD agent creates each business document in the assignment's order (requirements, BRD, PRD, SRS, personas, epics, user stories with acceptance criteria, QA checkpoints), each naming its agent on a `BMAD agent:` line.
- `team-practices.md`, Way of Working: the `.gitignore` bullet now names the `.bmad-core/` exception (BMAD's IDE command files under `.claude/commands/BMad/` stay excluded as AI tool settings); new bullets record the `_bmad/` naming mismatch, the BMAD agent document order, and that AI-DLC pauses before each document stage until the person activates the BMAD agent (the Analyst before Requirements Analysis).
- All other practices and rules are unchanged.

Sources for the change: the person's gate feedback above; the assignment's requirement to commit the BMAD folder and its prescribed document order; the installed BMAD version 4.44.3, which matches the provided `team-fullstack.txt` web bundle byte for byte and whose team-fullstack agents are Analyst, PM, UX Expert, Architect and PO (plus the orchestrator).

Unresolved: the assignment names the BMAD folder `_bmad/`, while BMAD 4.44.3 installs `.bmad-core/`. The person chose to keep 4.44.3 and commit `.bmad-core/` as the BMAD folder rather than change version or rename the folder. Whether a grader accepts `.bmad-core/` in place of `_bmad/` is not known; the mismatch is recorded in the SRS.

The pause before Requirements Analysis is a workflow instruction to the orchestrator, recorded here and in Way of Working; it is honoured after this stage is approved, not by this stage.

## Revision 2 (after approval, person's instruction)

The `_bmad/` versus `.bmad-core/` issue is resolved. BMAD 4.44.3 names `.bmad-core` 152 times across 32 framework files, in all 21 `.claude/commands/BMad/` files and in `install-manifest.yaml`, so a rename would break it and a copy would duplicate it. The person approved moving the framework unchanged into the real folder `_bmad/` and adding a relative symlink `.bmad-core -> _bmad`. Every referenced BMAD path was checked and resolves through the link. The Forbidden rule, the Way of Working bullets and the project note now name `_bmad/` and the symlink.
