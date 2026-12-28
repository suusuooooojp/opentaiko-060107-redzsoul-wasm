#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT_DIR/scripts/setup-env.sh"

PROJ="$ROOT_DIR/OpenTaiko.Wasm/OpenTaiko.Wasm.csproj"
OUT="$ROOT_DIR/dist"

echo "[wasm] Publishing $PROJ -> $OUT"
rm -rf "$OUT"
dotnet publish "$PROJ" -c Release -o "$OUT" --nologo 2>&1 | tee /tmp/wasm-build.log
echo "[wasm] Publish complete!"
ls -lh "$OUT/wwwroot/_framework" | head -n 30
