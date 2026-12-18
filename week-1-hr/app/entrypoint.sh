#!/bin/sh
# Container start: schema first, then the invented sample data (the seed command
# itself checks SEED_ON_START), then the web server.
set -eu

python app/manage.py migrate --noinput
python app/manage.py seed
python app/manage.py collectstatic --noinput
exec gunicorn --chdir app config.wsgi --bind 0.0.0.0:8000 --workers 2
