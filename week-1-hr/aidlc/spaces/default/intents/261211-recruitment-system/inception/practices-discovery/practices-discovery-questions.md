# Practices Discovery Questions

Five questions about how this project is built. Each has a suggested answer drawn from the assignment rules and AI-DLC's defaults. Put your choice after each `[Answer]:` tag.

## Question 1: Way of working
Your work goes into the `main` branch of one public GitHub repo, and you make every commit and push yourself (the AI only proposes commit messages). How should changes reach `main`, and should AI-DLC use its own per-Unit branches that are squash-merged into one commit each?

A. Push straight to `main` in small typed commits; AI-DLC writes code in the main checkout, with no per-Unit branches or squash merges (suggested)
B. Push straight to `main`, but let AI-DLC use per-Unit branches squash-merged into one commit each
C. Use pull requests into `main` for each Unit
X. Other (please specify)

[Answer]: A

## Question 2: Build a thin end-to-end slice first?
A walking skeleton is a minimal version that runs the whole way through, built first to prove the pieces connect before the real features go in (for example one table, one endpoint, one public page and one passing test, all started with one command).

A. No, go straight to the planned Units in the order delivery planning sets (suggested)
B. Yes, build the thin slice first and check it works before the real features
X. Other (please specify)

[Answer]: A

## Question 3: Testing
When are tests written, and what coverage must each part reach? (Every acceptance criterion and edge case gets a test named after it in every option.)

A. Write each layer's code, then its tests, and run them before the next layer; coverage at least 80% for the API and 65% for the web screens (suggested)
B. Write tests before the code (test-driven development), same coverage floors
C. Write each acceptance criterion as a runnable scenario first, then unit tests after the code; same coverage floors
X. Other (please specify)

[Answer]: C

## Question 4: Running and releasing
The assignment asks only for a local run, checked by the trainer on a fresh clone. How is the system run and checked?

A. Local run only (`docker compose up` or the stack's usual commands, in the README); the one test command, run locally before each push, is the quality gate; no hosted CI (suggested)
B. Local run only, plus a hosted CI workflow (for example GitHub Actions) that runs lint and tests on each push
X. Other (please specify)

[Answer]: A

## Question 5: Code style
The formatter and linter are picked with the tech stack at the architecture stage. Which limits apply?

A. Zero linter errors, no linter rule switched off to hide a warning, function complexity 15 or less, under 5% duplicated code, comments only for why, no packages with known high or critical vulnerabilities (suggested)
B. Same as A, with stricter limits (say which)
X. Other (please specify)

[Answer]: A
