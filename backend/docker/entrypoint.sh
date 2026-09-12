#!/usr/bin/env bash
set -e

# Attendre PostgreSQL (simple boucle)
echo "⏳ Waiting for Postgres at ${DB_HOST}:${DB_PORT}..."
until nc -z "${DB_HOST}" "${DB_PORT}"; do
  sleep 0.5
done
echo "✅ Postgres is up!"

# Migrations + collectstatic (si tu as des fichiers statiques)
python manage.py migrate --noinput

# Démarrer le serveur (dev: runserver; prod: gunicorn)
if [ "$DJANGO_ENV" = "production" ]; then
  echo "🚀 Starting Gunicorn..."
  exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 120
else
  echo "🚀 Starting Django runserver (dev)..."
  exec python manage.py runserver 0.0.0.0:8000
fi
