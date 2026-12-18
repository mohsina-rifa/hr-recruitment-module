# Infrastructure Design — Questions (u1-foundation)

BMAD agent: Architect (Winston)

Infrastructure for U1, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only: no cloud resources, no hosted CI, no staging or production. Later Units reuse it unchanged.

### Question 1: Where does it run?
A. Locally with Docker Compose (`db` and `app`), with no cloud resources
X. Other (please specify)

[Answer]: A — team.md Deployment; SRS Deployment

### Question 2: CI/CD
A. No hosted CI: `make lint` and `make test` run locally before every push; the person commits and pushes
X. Other (please specify)

[Answer]: A — team.md Deployment and Way of Working
