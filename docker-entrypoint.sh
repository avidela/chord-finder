#!/bin/bash
set -e

echo "Waiting for PostgreSQL to be ready..."
until pg_isready -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -q; do
  sleep 2
done
echo "PostgreSQL is ready!"

# Run database migrations
echo "Running database migrations..."
cd /app && flask db upgrade || echo "Migrations skipped (may already be up to date)"

# Seed the database with chord voicings
echo "Seeding database with chord voicings..."
cd /app && flask seed-db || echo "Seed skipped (data may already exist)"

echo "Starting the application..."
exec "$@"
