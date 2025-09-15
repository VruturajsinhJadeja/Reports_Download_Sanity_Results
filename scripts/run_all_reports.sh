#!/bin/sh
set -e
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)"

. "$ROOT_DIR/.venv/bin/activate" 2>/dev/null || true
python "$ROOT_DIR/scripts/reports_py/cli.py" --all --config "$ROOT_DIR/config/report_tasks.json"

