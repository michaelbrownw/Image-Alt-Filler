#!/usr/bin/env bash
set -euo pipefail

# Tiny wrapper to run the alt filler against a path.
DIR="$(cd "$(dirname "$0")" && pwd)"
python3 "$DIR/alt_filler.py" "$@"

