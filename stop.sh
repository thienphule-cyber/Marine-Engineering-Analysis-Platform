#!/bin/bash
# ==========================================================
# Marine Engineering Analysis Platform - Stop Script
# Stops the backend and frontend processes started by start.sh,
# using the PID files written to ./run/.
# ==========================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_DIR="$ROOT_DIR/run"

stop_process() {
  local name="$1"
  local pid_file="$RUN_DIR/$name.pid"

  if [ ! -f "$pid_file" ]; then
    echo "$name: no PID file found — nothing to stop."
    return
  fi

  local pid
  pid=$(cat "$pid_file")

  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
    echo "$name: stopped (PID $pid)."
  else
    echo "$name: process $pid not running (already stopped)."
  fi

  rm -f "$pid_file"
}

stop_process "backend"
stop_process "frontend"

echo ""
echo "All processes stopped."