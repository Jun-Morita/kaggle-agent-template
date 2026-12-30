#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

CONFIG_PATH="${1:-config.yaml}"
LOG_PATH="results/logs/run_$(date -u +%Y%m%dT%H%M%SZ).log"
mkdir -p "$(dirname "$LOG_PATH")"

# Edit this command for each competition.
status=0
uv run python train.py --config "$CONFIG_PATH" 2>&1 | tee "$LOG_PATH" || status=$?

# The last log line tells a later session whether a detached run finished.
echo "exit_status=$status" | tee -a "$LOG_PATH"
exit "$status"
