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

An open job's page has the apply form: full name, email and a CV, which must be a real PDF or DOCX file of at most 5 MB. Each email can apply once per job, whatever happens to the application later. The form works with JavaScript turned off; with it on, the browser checks the CV's size and type before sending.

## Applicants and their steps

Recruiters reach two panels from the header: **Jobs** (`/recruiter/`) and **Applicants** (`/recruiter/applicants`). The Applicants panel lists every applicant with their job, step and applied date (in Dhaka time), the number of applicants at each step, filters by job and step, and newest or oldest first. The filters and the page number stay in the address, and the list, filters and pages also work with JavaScript turned off.

Each applicant follows Applied → Screening → Interview → Offer → Hired. The **Move** dialog offers only the moves allowed from the applicant's current step:

- forward one step, or back one step with a reason;
- reject from any active step, and undo a rejection back to the step it came from, with a reason;
- record a withdrawal with a reason;
- Hired and Withdrawn are final, so they offer no move.

A refused move explains the current step and what is allowed, and the dialog stays open. If two recruiters move the same applicant at once, one move is saved and the other is asked to look again. A closed job never stops its applicants from being moved.

Interview → Offer is allowed once the applicant has a Completed interview. Until offers are added, Offer → Hired is always refused with a message: Hired needs an accepted offer.

The **History** button shows every move of an applicant, oldest first, with the recruiter, the time in Dhaka and the reason. The history can never be changed or deleted. The history panel also has **Download CV**, which only a signed-in recruiter can use; the CV downloads under the name it was uploaded with.

## Interviews

An applicant at the Interview step has a **Schedule interview** button on the Applicants panel. The dialog asks for an interviewer and a start and end date and time, always entered and shown in Dhaka time. Recruiters see every interview on the **Interviews** panel (`/recruiter/interviews`): upcoming Scheduled interviews first, soonest first, then the Completed and Cancelled ones, newest first. It filters by status and interviewer, and its filters and page number stay in the address. A Scheduled interview can be **rescheduled** (another time or interviewer) or **cancelled** with an optional reason.

Booking rules:

- The end must be after the start.
- No interview may touch a Friday or Saturday in Dhaka. The end itself is not part of the interview, so Thursday 23:00 to Friday 00:00 is allowed.
- An interviewer cannot have two interviews at the same time, and neither can an applicant, even across jobs. Back-to-back interviews (one ends at 11:00, the next starts at 11:00) are allowed. A clash is refused with "The interviewer is busy at that time." or "The applicant has another interview then.", and the dialog stays open. A cancelled interview frees its slot.
- When two recruiters book the same slot at once, exactly one booking is saved.
- Moving an applicant away from Interview cancels their Scheduled interviews; Completed interviews stay.

Interviewers sign in to **My interviews** (`/my/interviews`), which lists only their own interviews. Once an interview has ended, its **Complete** button asks for a note of at most 1,000 characters (required) and marks it Completed. Interviewers cannot move applicants or see other interviewers' interviews.

## Where CVs are kept

CVs are stored privately, outside the static files, under a random file name; only the recruiter-only download (`/api/v1/applications/<id>/cv`) sends them, and only as a download that is never cached. The folder is set by `PRIVATE_MEDIA_ROOT`: in Docker it is `/data/private/cvs` on the `private_media` volume, and on your machine `./build/private/cvs` by default. `docker compose down -v` deletes that volume together with the database volume, so CVs and applications are always removed together.

On start the app container applies the migrations, loads the invented seed data (only when `SEED_ON_START=true`, and only what is missing), collects the static files and starts gunicorn. The health check is <http://localhost:8000/api/v1/health>.

PostgreSQL is published on `127.0.0.1:55432` (setting `POSTGRES_HOST_PORT`), so it does not clash with a PostgreSQL already running on port 5432.

## Sign in with the seed users

All seed users are invented. Their password is the value of `SEED_USER_PASSWORD` in your `.env` (`Try-Acme-2026` in `.env.example`).

| Email | Role |
|---|---|
| `tanvir@acme.example` | Recruiter |
| `farhana@acme.example` | Interviewer |
| `rakib@acme.example` | Interviewer |

The seed also adds three open published jobs, one of them written in Bangla, one job the recruiter closed by hand and one whose deadline has passed, and four invented applications with small CV files on the open jobs, moved to Screening, Interview, Rejected and Withdrawn. The applicant at Interview gets two interviews: one Scheduled with Farhana on the next working day, 10:00 to 11:00, and one Completed with Rakib on the working day before. Jobs are seeded only when the database holds no job yet, applications only when it holds no application yet, moves only when no move has been made yet, and interviews only when no interview exists yet, so a database seeded by an older version keeps its data; to start again from the seed data, run `docker compose down -v` and then `docker compose up` (this deletes everything in the database and every stored CV).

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
