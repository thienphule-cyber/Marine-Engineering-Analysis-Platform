#!/bin/bash
# ==========================================================
# Marine Engineering Analysis Platform - Start Script
# Runs backend (FastAPI/uvicorn) and frontend (static server)
# in the background, then opens the app in your default browser,
# so you can close the terminal afterward.
# Logs and process IDs are written to ./run/ for stop.sh to use.
#
# Ports can be overridden if the defaults conflict with another
# project already running on this machine:
#   BACKEND_PORT=8001 FRONTEND_PORT=5501 ./start.sh
# ==========================================================

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
RUN_DIR="$ROOT_DIR/run"

# Allow overriding ports via environment variables; fall back to defaults.
BACKEND_PORT="${BACKEND_PORT:-8001}"
FRONTEND_PORT="${FRONTEND_PORT:-5501}"

mkdir -p "$RUN_DIR"

# ---- Helper: check if a TCP port is already in use by ANY process
# (not just ones started by this script) — catches conflicts with
# other projects, not just repeated runs of this one. ----
port_in_use() {
  local port="$1"
  lsof -i ":$port" -sTCP:LISTEN >/dev/null 2>&1
}

# ---- Helper: open a URL in the default browser, cross-platform ----
open_browser() {
  local url="$1"
  if command -v open >/dev/null 2>&1; then
    open "$url"                      # macOS
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$url" >/dev/null 2>&1  # Linux
  elif command -v start >/dev/null 2>&1; then
    start "$url"                     # Windows (Git Bash)
  else
    echo "Could not detect a command to open a browser automatically."
    echo "Open this URL manually: $url"
  fi
}

# ---- Guard: don't start if this project's own processes are already running ----
if [ -f "$RUN_DIR/backend.pid" ] && kill -0 "$(cat "$RUN_DIR/backend.pid")" 2>/dev/null; then
  echo "Backend already running (PID $(cat "$RUN_DIR/backend.pid")). Run ./stop.sh first if you want to restart."
  exit 1
fi

if [ -f "$RUN_DIR/frontend.pid" ] && kill -0 "$(cat "$RUN_DIR/frontend.pid")" 2>/dev/null; then
  echo "Frontend already running (PID $(cat "$RUN_DIR/frontend.pid")). Run ./stop.sh first if you want to restart."
  exit 1
fi

# ---- Guard: check ports aren't held by a DIFFERENT project ----
if port_in_use "$BACKEND_PORT"; then
  echo "Error: port $BACKEND_PORT is already in use by another process (not started by this script)."
  echo "  See what's using it:  lsof -i :$BACKEND_PORT"
  echo "  Or start this project on a different port:"
  echo "    BACKEND_PORT=8001 FRONTEND_PORT=5501 ./start.sh"
  exit 1
fi

if port_in_use "$FRONTEND_PORT"; then
  echo "Error: port $FRONTEND_PORT is already in use by another process (not started by this script)."
  echo "  See what's using it:  lsof -i :$FRONTEND_PORT"
  echo "  Or start this project on a different port:"
  echo "    BACKEND_PORT=8001 FRONTEND_PORT=5501 ./start.sh"
  exit 1
fi

# ---- Start backend ----
echo "Starting backend on port $BACKEND_PORT ..."
cd "$BACKEND_DIR"

if [ ! -d "venv" ]; then
  echo "Error: backend/venv not found. Run 'python -m venv venv && source venv/bin/activate && pip install -r requirements.txt' first."
  exit 1
fi

source venv/bin/activate
nohup python -m uvicorn app.main:app --host 127.0.0.1 --port "$BACKEND_PORT" \
  > "$RUN_DIR/backend.log" 2>&1 &
echo $! > "$RUN_DIR/backend.pid"
deactivate

# ---- Start frontend ----
echo "Starting frontend on port $FRONTEND_PORT ..."
cd "$FRONTEND_DIR"
nohup python3 -m http.server "$FRONTEND_PORT" \
  > "$RUN_DIR/frontend.log" 2>&1 &
echo $! > "$RUN_DIR/frontend.pid"

# ---- Persist the ports actually used, so stop.sh / status.sh agree ----
echo "$BACKEND_PORT" > "$RUN_DIR/backend.port"
echo "$FRONTEND_PORT" > "$RUN_DIR/frontend.port"

cd "$ROOT_DIR"

# ---- Wait briefly and confirm the backend is actually up ----
sleep 2
if curl -s "http://127.0.0.1:$BACKEND_PORT/health" > /dev/null; then
  echo "Backend is healthy at http://127.0.0.1:$BACKEND_PORT"
else
  echo "Warning: backend did not respond to a health check yet. Check run/backend.log for errors."
fi

# ---- Open the app in the default browser ----
FRONTEND_URL="http://127.0.0.1:$FRONTEND_PORT/index.html"
echo "Opening $FRONTEND_URL ..."
open_browser "$FRONTEND_URL"

echo ""
echo "=========================================="
echo " Marine Engineering Analysis Platform is running"
echo "=========================================="
echo " Frontend:  http://127.0.0.1:$FRONTEND_PORT"
echo " Backend:   http://127.0.0.1:$BACKEND_PORT"
echo " API docs:  http://127.0.0.1:$BACKEND_PORT/docs"
echo ""
echo " Logs: run/backend.log, run/frontend.log"
echo " To stop: ./stop.sh"
echo "=========================================="