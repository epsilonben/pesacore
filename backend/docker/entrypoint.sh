#!/usr/bin/env bash
set -e

DB_HOST="${POSTGRES_HOST:-db}"
DB_PORT="${POSTGRES_PORT:-5432}"
DB_USER="${POSTGRES_USER:-pont_bascule}"

echo "Waiting for Postgres at ${DB_HOST}:${DB_PORT}..."
until pg_isready -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_USER}" >/dev/null 2>&1; do
  sleep 0.5
done
echo "Postgres is up."

# Skip migrate when running tests (pytest uses SQLite via core.settings.test)
if [ "${SKIP_MIGRATE:-0}" != "1" ]; then
  echo "Running migrations..."
  python manage.py migrate --noinput
fi

exec "$@"
