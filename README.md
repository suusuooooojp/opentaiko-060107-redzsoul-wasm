# OpenTaiko 0.6.0.107 + RedzSoul Skin → WebAssembly

1:1 WebAssembly port of **OpenTaiko 0.6.0.107** (`0auBSQ/OpenTaiko`, commit `c8b2e7245a73c8556fe45c17ece4220126cb87ce`) with the **RedzSoul (Moshir-based) skin** (`RedzSoul/RedzSoul-OpenTaiko-Skin`), built on **.NET 10 (`browser-wasm` / `wasm-tools` / Emscripten 3.1.56)**.

## Status
- **Checkpoint 2 Verified (7/7 subsystems live in headless Chrome)**:
  - WebGL2 / GLES3 (`native/webgl2_bridge.c`) — PASS
  - Lua 5.4.7 (`lua54.a`) — PASS
  - SQLite 3.46.1 (`e_sqlite3.a` + `Microsoft.Data.Sqlite.Core`) — PASS
  - LMDB 0.9.33 (`liblmdb.a` + `lmdb_probe.o`) — PASS *(note: OpenTaiko 0.6.0.107 uses SQLite; LMDB is also built & verified per spec)*
  - SkiaSharp 2.88.8 (`SkiaSharp.NativeAssets.WebAssembly 2.88.8`) — PASS
  - HarfBuzzSharp 7.3.0.2 (`HarfBuzzSharp.NativeAssets.WebAssembly 7.3.0.2`) — PASS
  - Web Audio API (`OpenTaiko.Wasm/wwwroot/webaudio-bridge.js`) — PASS
- Full `FDK` + `OpenTaiko` (`BuildingAsLibrary=true`) integration and RedzSoul skin live gameplay verification are in progress (see [`docs/CHECKPOINT_REPORT.md`](docs/CHECKPOINT_REPORT.md)).

## Reproducible Build
```bash
# Using Docker
docker build -t opentaiko-060107-wasm .
docker run --rm -p 8080:8080 opentaiko-060107-wasm
```

Or locally with `.NET 10` SDK + `wasm-tools`:
```bash
bash scripts/fetch-sources.sh
bash scripts/build-native.sh
bash scripts/build-wasm.sh
python3 scripts/serve-dist.py --dir dist/wwwroot --port 8080
```
