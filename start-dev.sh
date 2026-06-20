#!/usr/bin/env bash
# ───────────────────────────────────────────────────────────
# Start both backend and frontend dev servers simultaneously
# ───────────────────────────────────────────────────────────
ROOT="$(cd "$(dirname "$0")" && pwd)"

cleanup() {
  echo ""
  echo "Shutting down..."
  kill $BACKEND_PID 2>/dev/null
  kill $FRONTEND_PID 2>/dev/null
  exit 0
}
trap cleanup INT TERM

echo "╔══════════════════════════════════════════════╗"
echo "║  Forest Tree ncRNA Database - Dev Mode       ║"
echo "╠══════════════════════════════════════════════╣"
echo "║  Backend:  http://localhost:8000             ║"
echo "║  API Docs: http://localhost:8000/docs        ║"
echo "║  Frontend: http://localhost:5173             ║"
echo "╚══════════════════════════════════════════════╝"

# Start backend
(cd "$ROOT/backend" && .venv/Scripts/python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000) &
BACKEND_PID=$!

# Start frontend
(cd "$ROOT/frontend" && npm run dev) &
FRONTEND_PID=$!

echo ""
echo "Press Ctrl+C to stop both servers."
wait
