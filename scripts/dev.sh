#!/usr/bin/env bash
# Starts the pack's mock GREATER API on http://127.0.0.1:8787, then the app on :8501.
# Ctrl+C stops both. A fresh start resets the mock's clock, outbox and reward codes.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p logs
up() { curl -fsS http://127.0.0.1:8787/ >/dev/null 2>&1; }

if up; then
  echo "Mock API already running on http://127.0.0.1:8787 (clock and outbox not reset)."
else
  uv run python mock-api/server.py >logs/mock-api.log 2>&1 &
  mock_pid=$!
  trap 'kill "$mock_pid" 2>/dev/null || true' EXIT
  for _ in $(seq 1 40); do up && break; sleep 0.25; done
  up || { echo "The mock API didn't start. See logs/mock-api.log."; exit 1; }
  echo "Mock API on http://127.0.0.1:8787 (fresh clock and outbox). Log: logs/mock-api.log"
fi
uv run streamlit run app.py
