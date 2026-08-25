#!/bin/sh
set -e

echo "Running database migrations with Alembic..."
alembic upgrade head

echo "Starting Ilmix FastAPI application..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
