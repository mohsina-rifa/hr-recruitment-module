# External Dependency Map

BMAD agent: Product Owner (Sarah)

A **Bolt** is one build pass over a piece of the work that ends in something that runs. This map lists anything outside the team that could hold a Bolt up. It draws on `requirements.md`, the SRS v1.1 and `team-practices.md`. The system runs locally only, with no third-party services or external APIs, so this map is short.

| Item | Owner | Lead time | Blocks | If it slips |
|---|---|---|---|---|
| Docker and Docker Compose on the person's machine | The person | Already installed, or minutes to install | Bolt 1 (`docker compose up`) | Run PostgreSQL and the app with the stack commands in the README |
| PyPI and npm package downloads (versions pinned in the SRS) | Public registries | Minutes | Bolt 1, and any Bolt that adds a library | Retry. The lock files are committed, so installs repeat exactly |
| Assignment deadline (only the last commit counts) | The course | Fixed | Bolt 6 release check | `main` stays working after every commit, so the last good commit always counts |

There are no external approvals, data windows or hand-offs to other teams.
