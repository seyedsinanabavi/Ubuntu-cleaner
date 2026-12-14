#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "Error: Python 3 was not found. Install it and try again." >&2
  exit 127
fi

exec "$PYTHON" "$SCRIPT_DIR/cleaner.py" "$@"
