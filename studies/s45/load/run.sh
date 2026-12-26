#!/bin/sh
set -eu
test "$#" -eq 3 || { echo "Supply S44.zip G44.zip L22.zip" >&2; exit 2; }
exec python3 "$(dirname "$0")/audit.py" "$@"
