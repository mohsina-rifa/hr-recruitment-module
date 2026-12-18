# One place for every command: install, start, seed, lint, audit and test.
# Settings come from .env (copy .env.example first).

-include .env
export

PYTHON ?= .venv/bin/python
# Bytecode caches go under build/ (git-ignored) instead of beside the sources.
export PYTHONPYCACHEPREFIX := $(CURDIR)/build/pycache

.PHONY: install up db seed lint audit test test-api test-web test-e2e openapi lock

install:
	test -d .venv || python3 -m venv .venv
	$(PYTHON) -m pip install --require-hashes -r requirements-dev.txt
	npm ci --prefix web
	npm ci --prefix e2e
	npm --prefix e2e exec -- playwright install chromium

up:
	docker compose up --build

db:
	docker compose up -d --wait db

seed: db
	SEED_ON_START=true $(PYTHON) app/manage.py seed

lint:
	$(PYTHON) -m ruff check app
	$(PYTHON) -m ruff format --check app
	$(PYTHON) -m djlint app/templates --lint
	$(PYTHON) -m djlint app/templates --check
	npm --prefix web run lint
	npm --prefix web run duplication

audit:
	$(PYTHON) -m pip_audit --require-hashes --disable-pip -r requirements-dev.txt
	npm audit --prefix web --audit-level=high
	npm audit --prefix e2e --audit-level=high

test: db test-api test-web test-e2e

test-api:
	$(PYTHON) app/manage.py collectstatic --noinput --verbosity 0
	$(PYTHON) -m pytest

test-web:
	npm --prefix web run test -- --coverage

# npm run starts in e2e/, where Playwright finds its config (which starts the app).
test-e2e:
	npm --prefix e2e run test

openapi:
	$(PYTHON) app/manage.py spectacular --file openapi.yaml --validate --fail-on-warn

lock:
	$(PYTHON) -m uv pip compile pyproject.toml --universal --python-version 3.13 --generate-hashes --no-header -q -o requirements.txt
	$(PYTHON) -m uv pip compile pyproject.toml --extra dev --universal --python-version 3.13 --generate-hashes --no-header -q -o requirements-dev.txt
