#!/usr/bin/env bash
set -euo pipefail

# Stages OpenTaiko 0.6.0.107 core runtime files + RedzSoul-OpenTaiko-Skin into
# dist/wwwroot/assets/ and generates manifest.json for browser MEMFS mounting.
#
# Usage:
#   scripts/prepare-assets.sh [--profile startup|core|full] [--out dist/wwwroot/assets]
#
# Profiles:
#   startup : Startup, Title, Config, Fonts, Modules, Databases, Lang(ja,en), Saves.db3 (~35 MB)
#   core    : Adds SongSelect, SongLoading, Game, Result, Sounds (default, fast full gameplay)
#   full    : Includes all Lang locales, full Global, full RedzSoul skin, and Songs/

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OTK_DIR="${REPO_ROOT}/OpenTaiko-0.6.0.107/OpenTaiko"
SKIN_SRC="${REPO_ROOT}/RedzSoul-OpenTaiko-Skin/System/RedzSoul-OpenTaiko-Skin"
GLOBAL_SRC="${REPO_ROOT}/OpenTaiko-0.6.0.107/OpenTaiko/Global"
OUT_DIR="${REPO_ROOT}/dist/wwwroot/assets"
PROFILE="startup"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile) PROFILE="$2"; shift 2 ;;
    --out) OUT_DIR="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 1 ;;
  esac
done

echo "[prepare-assets] Profile=${PROFILE} -> ${OUT_DIR}"
rm -rf "${OUT_DIR}"
mkdir -p "${OUT_DIR}"

# 1. Core root files
cp "${OTK_DIR}/BGScriptAPI.lua" "${OUT_DIR}/BGScriptAPI.lua"
cp "${OTK_DIR}/Saves.db3" "${OUT_DIR}/Saves.db3"

# 2. Databases & Encyclopedia
cp -r "${OTK_DIR}/Databases" "${OUT_DIR}/Databases"
cp -r "${OTK_DIR}/Encyclopedia" "${OUT_DIR}/Encyclopedia"

# 3. Lang (always ja + en + root font)
mkdir -p "${OUT_DIR}/Lang"
cp "${OTK_DIR}/Lang/font.ttf" "${OUT_DIR}/Lang/"
cp "${OTK_DIR}/Lang/font_LICENSE.txt" "${OUT_DIR}/Lang/"
if [[ "${PROFILE}" == "full" ]]; then
  cp -r "${OTK_DIR}/Lang/"* "${OUT_DIR}/Lang/"
else
  cp -r "${OTK_DIR}/Lang/ja" "${OUT_DIR}/Lang/ja"
  cp -r "${OTK_DIR}/Lang/en" "${OUT_DIR}/Lang/en"
fi

# 4. Global assets
if [[ "${PROFILE}" == "full" ]] && [[ -d "${REPO_ROOT}/RedzSoul-OpenTaiko-Skin/Global" ]]; then
  cp -r "${GLOBAL_SRC}" "${OUT_DIR}/Global"
  cp -rn "${REPO_ROOT}/RedzSoul-OpenTaiko-Skin/Global/"* "${OUT_DIR}/Global/" 2>/dev/null || true
else
  cp -r "${GLOBAL_SRC}" "${OUT_DIR}/Global"
fi

# 5. Songs directory
mkdir -p "${OUT_DIR}/Songs"
if [[ "${PROFILE}" == "full" ]] && [[ -d "${OTK_DIR}/Songs" ]]; then
  cp -r "${OTK_DIR}/Songs/"* "${OUT_DIR}/Songs/" 2>/dev/null || true
fi

# 6. RedzSoul-OpenTaiko-Skin
SKIN_DST="${OUT_DIR}/System/RedzSoul-OpenTaiko-Skin"
mkdir -p "${SKIN_DST}"

# Always copy all skin INI configs, Licenses, Fonts, and Lua Modules
cp "${SKIN_SRC}"/*.ini "${SKIN_DST}/"
cp "${SKIN_SRC}/SimpleStyle-README.txt" "${SKIN_DST}/" 2>/dev/null || true
cp -r "${SKIN_SRC}/Licenses" "${SKIN_DST}/Licenses"
cp -r "${SKIN_SRC}/Fonts" "${SKIN_DST}/Fonts"
cp -r "${SKIN_SRC}/Modules" "${SKIN_DST}/Modules"

# Graphics & Sounds based on profile
if [[ "${PROFILE}" == "startup" ]]; then
  mkdir -p "${SKIN_DST}/Graphics"
  cp "${SKIN_SRC}/Graphics/"*.png "${SKIN_DST}/Graphics/"
  for sub in 0_Startup 1_Title 2_Config 9_NamePlateEffect; do
    if [[ -d "${SKIN_SRC}/Graphics/${sub}" ]]; then
      cp -r "${SKIN_SRC}/Graphics/${sub}" "${SKIN_DST}/Graphics/${sub}"
    fi
  done
  mkdir -p "${SKIN_DST}/Sounds"
  for wav in "${SKIN_SRC}/Sounds/"*.ogg "${SKIN_SRC}/Sounds/"*.wav; do
    [[ -f "$wav" ]] && cp "$wav" "${SKIN_DST}/Sounds/"
  done
else
  cp -r "${SKIN_SRC}/Graphics" "${SKIN_DST}/Graphics"
  cp -r "${SKIN_SRC}/Sounds" "${SKIN_DST}/Sounds"
fi

# 7. Default Config.ini pointing to RedzSoul-OpenTaiko-Skin
cat > "${OUT_DIR}/Config.ini" <<'EOF'
[System]
SkinPath=System/RedzSoul-OpenTaiko-Skin/
WindowWidth=1280
WindowHeight=720
FullScreen=0
VSyncWait=1
SoundDeviceType=Bass
EnableGameEventBroadcasting=0
Lang=ja
EOF

# 8. Generate manifest.json (relative POSIX paths under /opentaiko)
python3 - "${OUT_DIR}" <<'PY'
import json, os, sys
root = sys.argv[1]
files = []
total_bytes = 0
for dirpath, dirnames, filenames in os.walk(root):
    dirnames.sort()
    filenames.sort()
    for fn in filenames:
        if fn == "manifest.json":
            continue
        full = os.path.join(dirpath, fn)
        rel = os.path.relpath(full, root).replace(os.sep, "/")
        files.append(rel)
        total_bytes += os.path.getsize(full)
manifest = {
    "root": "/opentaiko",
    "skin": "RedzSoul-OpenTaiko-Skin",
    "openTaikoVersion": "0.6.0.107",
    "fileCount": len(files),
    "totalBytes": total_bytes,
    "files": files,
}
with open(os.path.join(root, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print(f"[prepare-assets] Wrote manifest.json: {len(files)} files, {total_bytes / (1024*1024):.2f} MB")
PY
