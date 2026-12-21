#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOOLS="$ROOT/../.report-tools"
TECTONIC="$TOOLS/tex/tectonic"
if [ ! -x "$TECTONIC" ]; then
  echo "Không tìm thấy Tectonic tại $TECTONIC" >&2
  exit 1
fi
cd "$ROOT"
XDG_CACHE_HOME="$TOOLS/cache" "$TECTONIC" -X compile main.tex --outdir . --keep-logs
