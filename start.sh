#!/bin/sh

set -e

echo "Running database migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting Celery worker..."
celery -A config worker \
    --loglevel=info \
    --pool=solo \
    --concurrency=1 &

CELERY_PID=$!

echo "Starting Daphne..."
daphne -b 0.0.0.0 \
    -p "${PORT:-8000}" \
    config.asgi:application &

DAPHNE_PID=$!

trap 'kill "$CELERY_PID" "$DAPHNE_PID" 2>/dev/null || true' TERM INT EXIT

while kill -0 "$CELERY_PID" 2>/dev/null &&
      kill -0 "$DAPHNE_PID" 2>/dev/null; do
    sleep 2
done

exit 1