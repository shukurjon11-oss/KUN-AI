#!/usr/bin/env sh
# Railway "web" servisi: migratsiya → katalog → static → gunicorn.
set -e

cd /app/backend

echo "→ Migratsiyalar..."
python manage.py migrate --noinput

echo "→ Katalog (takroriy xavfsiz)..."
python manage.py seed_catalog

echo "→ Static fayllar..."
python manage.py collectstatic --noinput

echo "→ Gunicorn (port ${PORT:-8000})..."
exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --threads 4 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
