#!/bin/sh
# Migration script - runs alembic migrations

set -e

echo "Waiting for PostgreSQL..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 1
done

echo "PostgreSQL is ready!"

echo "Running migrations..."
cd /app
uv run alembic upgrade head

echo "Migrations completed successfully!"
