#!/bin/sh
# Started by Playwright's webServer. Each run gets a brand-new database so the
# browser tests never depend on data left by earlier runs or by the person.
set -eu

cd "$(dirname "$0")/../.."

if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

PYTHON="${PYTHON:-.venv/bin/python}"
E2E_PORT="${E2E_PORT:-8001}"
E2E_DB="${POSTGRES_DB}_e2e"

docker compose up -d --wait db
docker compose exec -T db dropdb --if-exists --force -U "$POSTGRES_USER" "$E2E_DB"
docker compose exec -T db createdb -U "$POSTGRES_USER" "$E2E_DB"

export POSTGRES_DB="$E2E_DB"
export SEED_ON_START=true
export DJANGO_DEBUG=false
# CVs of the test run go with the test database: a fresh, separate folder each time,
# never the person's own build/private.
export PRIVATE_MEDIA_ROOT="$PWD/build/e2e-private"
rm -rf "$PRIVATE_MEDIA_ROOT"

"$PYTHON" app/manage.py migrate --noinput
"$PYTHON" app/manage.py seed
"$PYTHON" app/manage.py collectstatic --noinput
exec "$PYTHON" -m gunicorn --chdir app config.wsgi --bind "127.0.0.1:$E2E_PORT" --workers 2
