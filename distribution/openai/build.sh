#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${1:-$ROOT/../../artifacts/seeulair-visitor-openai.zip}"
mkdir -p "$(dirname "$OUT")"
python3 "$ROOT/../../scripts/validate_openai_package.py" --package-root "$ROOT" --report "$ROOT/../../artifacts/openai-validation-report.json"
python3 "$ROOT/../../scripts/mcp_smoke_test.py" --report "$ROOT/../../artifacts/mcp-smoke-test.json"
TMP_DIR="$(mktemp -d)"
TMP_ARCHIVE="$TMP_DIR/package.zip"
(cd "$ROOT" && zip -qr "$TMP_ARCHIVE" plugin.json mcp.json assets skills)
mv -f "$TMP_ARCHIVE" "$OUT"
rmdir "$TMP_DIR"
echo "ZIP artifact: $OUT"
