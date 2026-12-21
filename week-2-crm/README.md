# CRM Sales Follow-ups

A follow-up tool for Acme Tees. Salespeople record and track planned calls for their own leads. A manager sees every lead, assigns and reassigns leads, and reviews team numbers. This repository holds the delivered units so far: U1 (foundation and access: the Django API and database, sign-in with roles, seed data, and the login screen), U2 (leads and assignment: create, list, view and reassign leads, with a history entry for each change) and U3 (follow-up planning and lifecycle: plan, mark Done, cancel and reschedule a salesperson's follow-ups).

Times are stored in UTC and shown in Dhaka time (UTC+6).

## Setup

Requirements: Python 3.14, Node.js 22 LTS with npm, and Docker with Docker Compose.

```bash
make install
```

`make install` creates the project virtual environment in `.venv`, copies `.env.example` to `.env` when `.env` is missing, installs the Python and JavaScript packages, and installs the Chromium browser used by the end-to-end tests. The values in `.env.example` are fake. Set real local values in `.env` only, and never commit `.env`.

If port 5432 is already in use on your machine, set `POSTGRES_PORT` in `.env` to a free port. Compose publishes the database on that port.

## Usage

Start the database and the application with one command:

```bash
docker compose up --build
```

Then open http://localhost:8000/login/ and sign in with a seeded account:

- Manager: `manager@example.test`, password from `SEED_MANAGER_PASSWORD` in `.env`.
- Salesperson: `salesperson1@example.test`, password from `SEED_SALESPERSON_PASSWORD` in `.env`.

The seed data loads once on first start and adds nothing on later starts. It includes six made-up sample leads, spread over the three seeded salespeople, so the lead screens have something to show at once.

### Lead screens (U2)

After signing in, use the nav at the top:

- **Leads** (`/leads/`): a salesperson sees only the leads they own; a manager sees every lead. Each row shows the lead name and the owner's name. The list shows 50 leads per page; use Previous page and Next page.
- **Create lead** (`/leads/new/`, managers only): enter a lead name (up to 200 characters, Bangla or English) and choose one salesperson as the owner. A bad field is named beside the field. A salesperson is not offered this screen, and the server refuses a salesperson who calls it directly.
- **Lead detail** (click a lead): shows the name, the owner's name and the created time in Dhaka time (UTC+6). A manager also sees **Reassign lead**: choose a different salesperson and press Reassign. Choosing the current owner or a manager is refused.

Every screen works with the keyboard and at 375 px wide. Creating and reassigning a lead each write a history entry (CREATED, REASSIGNED). Reassigning also moves the lead's Planned follow-ups to the new owner; if one of them lands on the same date and minute as a Planned follow-up of the new owner, the whole reassignment is refused and the response lists every clash.

### Follow-up screens (U3)

On a lead you own, the lead detail page lists its follow-ups in Dhaka time, oldest first:

- **Plan a follow-up**: choose Call or Meeting, a Dhaka date and start time, and a note (up to 1000 characters). A time in the past, or a time that clashes with another Planned follow-up of yours at the same minute, is refused with a message beside the field.
- **Mark Done** needs an outcome; **Cancel follow-up** needs a reason; **Reschedule** takes a new Dhaka date and time. Done and Cancelled follow-ups are locked: no control is shown for them and the server refuses any change.

A manager sees the follow-ups of every lead but no plan, Done, cancel or reschedule control. Each planning, rescheduling, Done and cancel action writes a history entry.

The follow-up endpoints are under `/api/leads/<id>/follow-ups` and `/api/follow-ups/<id>/{done,cancel,reschedule}`.

### Worklist screen (U4)

A salesperson opens **Worklist** in the header (`/worklist/`, `/api/worklist`). It lists only the caller's own Planned follow-ups in three sections, judged on today's Dhaka calendar day, read again on every request:

- **Overdue**: any follow-up on an earlier Dhaka day.
- **Today**: any follow-up on today's Dhaka day, at any hour. Today runs from 00:00 to 23:59 Dhaka time, which is 18:00 UTC the day before up to 18:00 UTC.
- **Upcoming**: any follow-up on a later Dhaka day, weekends included.

Each section is sorted by scheduled time, then by id, and shows 50 rows per page; the page number applies to all three sections. Each section shows the count on its page, not a total. Done, Cancel and Reschedule use the same rules as the lead page: a reschedule to a past time or onto another Planned follow-up of yours at the same minute is refused. Opening the worklist writes nothing and records no history. A manager gets 403 on the worklist and is sent to the lead list. Every time shown is in Dhaka time with the label "Dhaka time".

### Team and history screens (U5)

- **Team** (`/team/`, managers only, in the header): one row per salesperson with the name, the Overdue count (their Planned follow-ups on an earlier Dhaka day) and the Done-this-week count (their Done follow-ups completed in the week). The week runs from the most recent Sunday 00:00 Dhaka time to the following Sunday 00:00 Dhaka time, and the page shows both edges in Dhaka time. The counts are read on every request. A salesperson gets 403 on this page and on `/api/team`.
- **History** (`/leads/<id>/history/`, from the lead page, **View history**): the lead's entries in order, each with the actor's name, the time in Dhaka time with the label "Dhaka time", and the facts of the event. A manager reads any lead; a salesperson reads only their own. Another salesperson's lead, or a lead that does not exist, gives 404.
- The history API is `/api/leads/<id>/history`. The entry route `/api/leads/<id>/history/<event>` answers 405 to PUT, PATCH and DELETE: history has no edit or delete.
- The database refuses any UPDATE, DELETE or TRUNCATE on the history table, and refuses a change to a follow-up's lead, or to its completion time once it is Done or Cancelled. These are PostgreSQL triggers from the migrations, so they hold even for a direct database session.

The API schema is committed at `docs/api/openapi.yaml`. To regenerate it after an API change, and check it with warnings as failures:

```bash
set -a; . ./.env; set +a; .venv/bin/python manage.py spectacular --file docs/api/openapi.yaml --validate --fail-on-warn
```

## Test

Docker must be running, because the tests use the Compose database.

```bash
make test
```

`make test` runs the API and unit tests with pytest (API line coverage must reach 80%), the screen tests with Vitest (web line coverage must reach 65%), and the browser tests with Playwright. Coverage reports are written to `reports/`.

To run only the U2 (leads and assignment) tests, with no coverage floor for the partial run:

```bash
make test-u2
```

To run only the U5 (team numbers and lead history) tests:

```bash
make test-u5
```

Other checks:

```bash
make lint    # Ruff, djLint and ESLint; all must report no errors
make audit   # pip-audit and npm audit; no known high or critical issues
```
