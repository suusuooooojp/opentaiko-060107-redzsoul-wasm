#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PARENT_DIR="$(cd "$ROOT_DIR/.." && pwd)"

OTK_DIR="${OTK_DIR:-$ROOT_DIR/OpenTaiko-0.6.0.107}"
SKIN_DIR="${SKIN_DIR:-$ROOT_DIR/RedzSoul-OpenTaiko-Skin}"

if [ ! -e "$OTK_DIR/.git" ]; then
  if [ -e "$PARENT_DIR/OpenTaiko-0.6.0.107/.git" ]; then
    ln -sfn "$PARENT_DIR/OpenTaiko-0.6.0.107" "$OTK_DIR"
    echo "[fetch] Linked existing $PARENT_DIR/OpenTaiko-0.6.0.107"
  else
    git clone --depth 1 --branch 0.6.0.107 https://github.com/0auBSQ/OpenTaiko.git "$OTK_DIR"
  fi
fi

if [ ! -e "$SKIN_DIR/.git" ]; then
  if [ -e "$PARENT_DIR/RedzSoul-OpenTaiko-Skin/.git" ]; then
    ln -sfn "$PARENT_DIR/RedzSoul-OpenTaiko-Skin" "$SKIN_DIR"
    echo "[fetch] Linked existing $PARENT_DIR/RedzSoul-OpenTaiko-Skin"
  else
    git clone --depth 1 https://github.com/RedzSoul/RedzSoul-OpenTaiko-Skin.git "$SKIN_DIR"
  fi
fi

echo "[fetch] OpenTaiko commit: $(git -C "$OTK_DIR" rev-parse HEAD)"
echo "[fetch] RedzSoul skin commit: $(git -C "$SKIN_DIR" rev-parse HEAD)"
