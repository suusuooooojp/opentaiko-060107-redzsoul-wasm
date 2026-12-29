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
elif [[ "${PROFILE}" == "select" || "${PROFILE}" == "play" ]] && [[ -d "${OTK_DIR}/Songs/05 OpenTaiko Chapter V/180 - Katharsis Remix" ]]; then
  mkdir -p "${OUT_DIR}/Songs/05 OpenTaiko Chapter V"
  cp -r "${OTK_DIR}/Songs/05 OpenTaiko Chapter V/180 - Katharsis Remix" "${OUT_DIR}/Songs/05 OpenTaiko Chapter V/"
  [[ -f "${OTK_DIR}/Songs/05 OpenTaiko Chapter V/box.def" ]] && cp "${OTK_DIR}/Songs/05 OpenTaiko Chapter V/box.def" "${OUT_DIR}/Songs/05 OpenTaiko Chapter V/"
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
elif [[ "${PROFILE}" == "select" ]]; then
  mkdir -p "${SKIN_DST}/Graphics"
  cp "${SKIN_SRC}/Graphics/"*.png "${SKIN_DST}/Graphics/"
  for sub in 0_Startup 1_Title 2_Config 3_SongSelect 4_SongLoading 9_NamePlateEffect; do
    if [[ -d "${SKIN_SRC}/Graphics/${sub}" ]]; then
      cp -r "${SKIN_SRC}/Graphics/${sub}" "${SKIN_DST}/Graphics/${sub}"
    fi
  done
  mkdir -p "${SKIN_DST}/Sounds"
  for wav in "${SKIN_SRC}/Sounds/"*.ogg "${SKIN_SRC}/Sounds/"*.wav; do
    [[ -f "$wav" ]] && cp "$wav" "${SKIN_DST}/Sounds/"
  done
elif [[ "${PROFILE}" == "play" ]]; then
  mkdir -p "${SKIN_DST}/Graphics"
  cp "${SKIN_SRC}/Graphics/"*.png "${SKIN_DST}/Graphics/"
  for sub in 0_Startup 1_Title 2_Config 3_SongSelect 4_SongLoading 5_Game 6_Result 9_NamePlateEffect; do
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
PreAssetsLoading=0
Lang=ja

[DrumsKeyAssign]
LeftRed=K015
RightRed=K019
LeftBlue=K013
RightBlue=K020
LeftRed2P=K011
RightRed2P=K023
LeftBlue2P=K012
RightBlue2P=K047
LeftRed3P=
RightRed3P=
LeftBlue3P=
RightBlue3P=
LeftRed4P=
RightRed4P=
LeftBlue4P=
RightBlue4P=
LeftRed5P=
RightRed5P=
LeftBlue5P=
RightBlue5P=
Clap=K017
Clap2P=
Clap3P=
Clap4P=
Clap5P=
Decide=K015,K019,K0117
Cancel=K052
LeftChange=K013
RightChange=K020

[SystemKeyAssign]
Capture=K065
SongVolumeIncrease=K074
SongVolumeDecrease=K0115
DisplayHits=K057
DisplayDebug=K049
QuickConfig=K055
NewHeya=K062
SortSongs=K0126
ToggleAutoP1=K056
ToggleAutoP2=K057
ToggleTrainingMode=K060
CycleVideoDisplayMode=K058

[TrainingKeyAssign]
TrainingIncreaseScrollSpeed=K0132
TrainingDecreaseScrollSpeed=K050
TrainingIncreaseSongSpeed=K047
TrainingDecreaseSongSpeed=K012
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
