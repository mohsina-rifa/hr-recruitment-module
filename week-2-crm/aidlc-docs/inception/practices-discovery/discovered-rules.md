# Discovered Rules

> Revision 2. Each rule is one list item. Sources: the person's Request Changes
> at the approval gate and the binding guidance files.

## Mandated

- ALWAYS commit `_bmad/` and `aidlc-docs/`.
- ALWAYS commit `aidlc-state.md`, `audit.md` and every answered question file, kept current from the first prompt.
- ALWAYS answer every AI-DLC question in its `[Answer]` line.
- ALWAYS write each business document (requirements, BRD, PRD, SRS, personas, epics, user stories, QA checkpoints) as a `.md` file with an Excel copy in `aidlc-docs/`.
- ALWAYS write the line `BMAD agent: <name>` in each business document, naming the BMAD agent that wrote it.
- ALWAYS follow the BMAD documentation order: requirements, BRD, PRD, SRS, personas, epics, user stories with acceptance criteria, QA checkpoints.
- ALWAYS write each user story with at least one acceptance criterion in Given / When / Then form.
- ALWAYS remove every template placeholder line (text in angle brackets) before a document is handed in.
- ALWAYS work directly on `feature/week-2-crm`.
- ALWAYS make commits by hand in small steps, one logical change per commit.
- ALWAYS start every commit message with its type: `feat`, `fix`, `refactor`, `docs`, `test` or `chore`.
- ALWAYS commit `.env.example` with every setting and fake values only.
- ALWAYS commit the dependency lock file.
- ALWAYS give every acceptance criterion and every edge case at least one test, named after it.
- ALWAYS call each API endpoint in an API test once with good input and once with bad input, and check the status code and the body.
- ALWAYS keep unit tests away from the database and the network.
- ALWAYS write a coverage report for each part when the test command runs.
- ALWAYS keep the per-part line-coverage thresholds: API at least 80%, web at least 65%, as the assignment's example states (`common-instructions.md`, Test item 8), each measured and reported per part by the test command.
- ALWAYS keep tests in their own folders, with their config, fixtures and test data committed.
- ALWAYS write a test for every bug that is fixed.
- ALWAYS run every test and the linters locally before handing work in.
- ALWAYS provide root `Makefile` targets `install`, `test`, `lint` and `audit` that work on a fresh clone.
- ALWAYS keep a Dockerfile beside each part that needs one, with a `.dockerignore` beside it covering `.git` and `.env`.
- ALWAYS make `docker compose up` build and start every service on a fresh clone.
- ALWAYS keep the starter's `.gitignore` in use, narrowed only to the excluded items listed under Forbidden.

## Forbidden

- NEVER commit `.env`, a password, a key, a token or any other secret, and never leave one in the history.
- NEVER commit course materials: the question paper, the brief or the session transcript.
- NEVER commit `CONTEXT.md`.
- NEVER commit AI tool folders, their skills or their settings (for example `.claude/`).
- NEVER name an AI tool as co-author in any commit message or trailer.
- NEVER commit or push from AI-DLC; the user makes every commit by hand.
- NEVER create a branch per Unit, per Bolt or per feature, and never use Construction worktrees for this team.
- NEVER deploy to a hosted environment; execution is local only.
- NEVER set up CI pipelines in this intent.
- NEVER lower the per-part coverage thresholds (API 80%, web 65%), skip a test or switch off a linter rule to make a step pass.
- NEVER leave a template placeholder line in a business document.
- NEVER leave an `[Answer]` line blank.
- NEVER write a document that the course does not list.
- NEVER add a test that always passes regardless of the implementation.
