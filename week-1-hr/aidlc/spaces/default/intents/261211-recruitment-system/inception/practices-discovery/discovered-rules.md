# Discovered Rules

> Hard constraints the person stated in this session as binding instructions, together with the assignment's hand-in rules they affirmed. Thresholds and habits (coverage floors, complexity and duplication limits, small commits, the one test command) stay in `team-practices.md`.

## Mandated

- ALWAYS start every commit message with its type: `feat`, `fix`, `refactor`, `docs`, `test` or `chore`.
- ALWAYS give every acceptance criterion and every edge case at least one test, named after it.
- ALWAYS commit `.env.example` and the dependency lock file, and never commit `.env`.
- ALWAYS put a `.dockerignore` covering `.git` and `.env` beside each Dockerfile.
- ALWAYS have the appropriate BMAD agent create each business document, in the assignment's order: requirements, BRD, PRD, SRS, personas, epics, user stories with acceptance criteria, QA checkpoints, each naming its agent on a `BMAD agent:` line.

## Forbidden

- NEVER list an AI tool as author or co-author of a commit.
- NEVER let the AI run git commands; it only proposes commit messages.
- NEVER commit secrets, passwords, keys or tokens.
- NEVER commit AI tool folders, their skills or their settings, except the BMAD framework folder `_bmad/` (BMAD 4.44.3) and the `.bmad-core` symlink that points to it, which the assignment requires to be committed.
- NEVER switch off a linter rule to hide a warning.
- NEVER use a dependency with a known high or critical vulnerability.
