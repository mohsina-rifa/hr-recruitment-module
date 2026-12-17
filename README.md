# HR Recruitment Module

A recruitment system for a small company: recruiters write and publish job posts, and staff sign in to the recruiter screen or to "My interviews". It runs locally only.

Stack: Python 3.13, Django 5.2 with Django REST Framework, PostgreSQL 17, Alpine.js (CSP build) on server-rendered pages. The API is described in `openapi.yaml`.

## Start the system

You need Docker with Docker Compose.

```sh
cp .env.example .env
docker compose up
```

Then open <http://localhost:8000/> for the public job list (search, filters and each job's own page at `/jobs/<id>`; they work with JavaScript turned off), or <http://localhost:8000/login> for staff.

An open job's page has the apply form: full name, email and a CV, which must be a real PDF or DOCX file of at most 5 MB. Each email can apply once per job. The form works with JavaScript turned off; with it on, the browser checks the CV's size and type before sending.

## Where CVs are kept

CVs are stored privately, outside the static files, under a random file name; no address on the site serves them. The folder is set by `PRIVATE_MEDIA_ROOT`: in Docker it is `/data/private/cvs` on the `private_media` volume, and on your machine `./build/private/cvs` by default. `docker compose down -v` deletes that volume together with the database volume, so CVs and applications are always removed together.

On start the app container applies the migrations, loads the invented seed data (only when `SEED_ON_START=true`, and only what is missing), collects the static files and starts gunicorn. The health check is <http://localhost:8000/api/v1/health>.

PostgreSQL is published on `127.0.0.1:55432` (setting `POSTGRES_HOST_PORT`), so it does not clash with a PostgreSQL already running on port 5432.

## Sign in with the seed users

All seed users are invented. Their password is the value of `SEED_USER_PASSWORD` in your `.env` (`Try-Acme-2026` in `.env.example`).

| Email | Role |
|---|---|
| `tanvir@acme.example` | Recruiter |
| `farhana@acme.example` | Interviewer |
| `rakib@acme.example` | Interviewer |

The seed also adds three open published jobs, one of them written in Bangla, one job the recruiter closed by hand and one whose deadline has passed, and three invented applications with small CV files on the open jobs. Jobs are seeded only when the database holds no job yet, and applications only when it holds no application yet, so a database seeded by an older version keeps its data; to start again from the seed data, run `docker compose down -v` and then `docker compose up` (this deletes everything in the database and every stored CV).

## Run the tests

You need Python 3.13 or later, Node.js 22.13 or later, and Docker (the tests use the PostgreSQL container).

```sh
cp .env.example .env    # if you have not done so already
make install            # Python virtual environment, npm packages, Playwright's Chromium
make test               # API, web and browser tests, each with its own coverage report
```

`make test` starts the database container, then runs:

- the API tests with pytest (coverage floor 80%, report in `coverage/python/`),
- the web script tests with Vitest (coverage floor 65%, report in `coverage/web/`),
- the browser tests with Playwright on a desktop and a phone screen (report in `coverage/e2e-report/`). Playwright starts its own copy of the app on port 8001 with a separate test database.

Other targets:

| Command | What it does |
|---|---|
| `make lint` | Ruff, djLint, ESLint and the jscpd duplication check |
| `make audit` | pip-audit and npm audit for known vulnerabilities |
| `make openapi` | Regenerate and validate `openapi.yaml` |
| `make seed` | Load the seed data into the running database |
| `make up` | Same as `docker compose up --build` |

## Settings

Every setting is listed in `.env.example` with an invented value. Copy it to `.env` and change what you need; `.env` is never committed. Set your own long random `DJANGO_SECRET_KEY` and `POSTGRES_PASSWORD` if the system is used anywhere other than your own machine.
