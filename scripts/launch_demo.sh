#!/usr/bin/env bash
set -euo pipefail

# One-command launcher for MindWire Product Server (:8780) + optional Live GPU Worker tunnel (:18790)
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${MINDWIRE_PORT:-8780}"
GPU_PORT="${MINDWIRE_GPU_PORT:-18790}"

echo "=== MindWire Live Neural Circuit Breaker ==="
echo "Repo: $ROOT_DIR"
echo "Web UI: http://127.0.0.1:${PORT}"

if curl -sf "http://127.0.0.1:${GPU_PORT}/health" >/dev/null 2>&1; then
  echo "Live GPU Worker detected on 127.0.0.1:${GPU_PORT}!"
else
  echo "Note: Live GPU Worker tunnel not detected on :${GPU_PORT} (UI will display Verified GPU Traces until tunnel is opened)."
  echo "To enable live RTX 3090 / A100 inference:"
  echo "  ssh -N -L ${GPU_PORT}:127.0.0.1:${GPU_PORT} workstation &"
fi

export MINDWIRE_PORT="${PORT}"
export MINDWIRE_GPU_URL="http://127.0.0.1:${GPU_PORT}"
exec python3 "${ROOT_DIR}/mindwire/server.py"
