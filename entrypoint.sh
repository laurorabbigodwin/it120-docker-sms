#!/bin/sh
set -e

echo "==> Applying database migrations"
python manage.py migrate --noinput

echo "==> Collecting static files"
python manage.py collectstatic --noinput

# Create the first admin user from environment variables (only if it does not exist yet)
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py createsuperuser --noinput \
    --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" 2>/dev/null \
    && echo "==> Admin user '$DJANGO_SUPERUSER_USERNAME' created" \
    || echo "==> Admin user already exists"
fi

echo "==> Starting Gunicorn on 0.0.0.0:8000"
exec gunicorn sms_project.wsgi:application --bind 0.0.0.0:8000 --workers 2 --access-logfile -
