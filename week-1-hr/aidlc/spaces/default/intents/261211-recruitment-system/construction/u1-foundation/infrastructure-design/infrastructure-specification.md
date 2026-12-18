# Infrastructure Specification — u1-foundation

BMAD agent: Architect (Winston)

Infrastructure for U1, from its `performance-design.md`, `reliability-design.md`, `security-design.md`, `scalability-design.md`, `observability-design.md` and `logical-components.md`, its `functional-spec.md`, `components.md`, the approved SRS v1.1 Deployment section and `team.md` Deployment. It runs locally only: no cloud resources, no hosted CI, no staging or production. Later Units reuse it unchanged.

## Deployment

| Item | Value |
|---|---|
| Target | The developer's machine, with Docker Compose |
| Start | `docker compose up --build` |
| Stop | `docker compose down` (keeps data); `docker compose down -v` is a destructive reset, not a rollback |
| Rollback | Revert to the previous working commit on `main` |

## Services

| Service | Image | Ports | Health | Config |
|---|---|---|---|---|
| `db` | `postgres:17` | 5432 on the compose network; also published on loopback only as `127.0.0.1:55432` for host-side tests, because host port 5432 was already in use | `pg_isready` | `POSTGRES_*` from `.env`; named volume `pgdata` |
| `app` | built from `app/Dockerfile` (`python:3.13-slim`) | 8000 → 8000 | waits for `db` healthy; `GET /api/v1/health` | Entrypoint: `migrate`, then `seed` if `SEED_ON_START=true`, then Gunicorn; WhiteNoise for static files; named volume for private CVs (used from u3) |

## Shared

| Item | Decision |
|---|---|
| Settings | Environment variables only: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` (false by default), `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL` or `POSTGRES_*`, `PRIVATE_MEDIA_ROOT`, `SEED_ON_START` (set to `true` in `.env.example`, so the first start loads the seed); all listed in the committed `.env.example` with no real secrets; `.env` git-ignored |
| Docker hygiene | `app/.dockerignore` beside the Dockerfile excludes at least `.git` and `.env` |
| Database extensions | `btree_gist` enabled by the first migration |
| Test database | pytest-django creates its own; Playwright's `webServer` starts a fresh migrated and seeded app on its own port |
| Makefile | `install`, `up`, `seed`, `test`, `lint`, `audit` |
