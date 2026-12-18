# Infrastructure Design Questions — u5-interviews

BMAD agent: Architect (Winston)

There are no open questions. These are already decided:
- **Deployment:** local only, with `docker compose up` (team.md Deployment).
- **Containers:** the U1 `db` and `app` containers.
- **Database extension:** PostgreSQL 17 with `btree_gist`, which U1 already installs.
- **Settings:** environment variables, listed in `.env.example`.
- **Quality gate:** no hosted CI. The local gate is `make lint`, `make audit` and `make test`.
