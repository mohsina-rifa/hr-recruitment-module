# Root Makefile. Works on a fresh clone with Python 3.14, Node.js 22 LTS, npm and Docker
# Compose (the database runs in Docker). No hand-made .env is needed: `install` copies it.

PYTHON_BIN ?= python3.14
VENV ?= .venv
PYTHON := $(VENV)/bin/python
COMPOSE ?= docker compose

.PHONY: install test test-u1 test-u2 test-u3 test-u4 test-u5 test-api test-screen test-e2e lint audit db-up

$(VENV)/bin/python:
	$(PYTHON_BIN) -m venv $(VENV)

.env:
	cp .env.example .env

install: $(VENV)/bin/python .env
	$(PYTHON) -m pip install -r requirements-dev.txt
	$(PYTHON) -m pip freeze --exclude-editable > requirements.lock
	npm install
	npx playwright install chromium
	mkdir -p static/vendor
	cp node_modules/@alpinejs/csp/dist/cdn.min.js static/vendor/alpine.js

db-up: .env
	$(COMPOSE) up -d --wait database

test: test-api test-screen test-e2e

# U1 is the whole first Unit, so the unit-scoped run is the same suite as `test`.
test-u1: test

# U2 files only, so no coverage floor applies to this partial run; `make test` measures the floors.
test-u2: db-up
	set -a; . ./.env; set +a; $(PYTHON) -m pytest tests/unit/test_lead_rules.py \
		tests/api/test_lead_model.py tests/api/test_leads_api.py tests/api/test_lead_seed.py
	npx vitest run tests/screen/leads.test.mjs

# U3 files only: the follow-up rules, database, API tests and the follow-up screen test.
# The coverage floors are measured by `make test`, not here.
test-u3: db-up
	set -a; . ./.env; set +a; $(PYTHON) -m pytest tests/unit/test_followups_rules.py \
		tests/db/test_followups_schema.py tests/api/test_followups_api.py
	npx vitest run tests/screen/followups.test.mjs

# U4 files only: the worklist rules, API tests and the worklist screen test. The coverage floors
# are measured by `make test`, not here. U4 adds no migration, Compose service or other target.
test-u4: db-up
	set -a; . ./.env; set +a; $(PYTHON) -m pytest tests/unit/test_worklist_rules.py \
		tests/api/test_worklist_api.py
	npx vitest run tests/screen/worklist.test.mjs

# U5 files only: the team and history rules, database triggers, API tests and the two screen
# tests. The coverage floors are measured by `make test`, not here. U5 adds no Compose service.
test-u5: db-up
	set -a; . ./.env; set +a; $(PYTHON) -m pytest tests/unit/test_team_rules.py \
		tests/unit/test_history_rules.py tests/db/test_history_triggers.py \
		tests/api/test_team_api.py tests/api/test_history_api.py tests/api/test_history_pages.py
	npx vitest run tests/screen/team.test.mjs tests/screen/history.test.mjs

test-api: db-up
	set -a; . ./.env; set +a; $(PYTHON) -m pytest tests/unit tests/api tests/db \
		--cov --cov-report=term --cov-report=xml:reports/api-coverage.xml \
		--cov-report=html:reports/api-html --cov-fail-under=80

test-screen:
	npx vitest run --coverage

test-e2e: db-up
	set -a; . ./.env; set +a; npx playwright test --config e2e/playwright.config.mjs

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .
	$(PYTHON) -m djlint templates --lint
	$(PYTHON) -m djlint templates --check
	npx eslint .

audit:
	$(PYTHON) -m pip_audit -r requirements.txt
	npm audit --audit-level=high
