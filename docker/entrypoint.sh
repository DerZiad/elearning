#!/bin/sh
# Prepare the database, then start the web server.
set -e

echo "==> Applying database migrations"
python manage.py migrate --noinput

echo "==> Loading exercises and demo accounts"
python manage.py seed

echo "==> Deutsch Lernen is ready on http://localhost:${APP_PORT:-8000}"
exec "$@"
