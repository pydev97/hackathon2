#!/usr/bin/env bash
# Quick-start dev script: starts infra + backend + frontend
set -e

echo "Starting infrastructure..."
docker compose up -d
sleep 3

echo "Starting backend..."
cd apps/api
uv sync 2>/dev/null || true
uv run alembic upgrade head
uv run uvicorn src.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ../..

echo "Starting frontend..."
cd apps/web
pnpm install
pnpm dev &
FRONTEND_PID=$!
cd ../..

echo ""
echo "✓ Backend:  http://localhost:8000"
echo "✓ API docs: http://localhost:8000/docs"
echo "✓ Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; docker compose stop" EXIT
wait
