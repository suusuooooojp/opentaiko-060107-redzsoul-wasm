# Checkpoint Report

## Checkpoint 1 (Completed & Pushed)
- Created target repository: `https://github.com/suusuooooojp/opentaiko-060107-redzsoul-wasm`
- Cloned exact upstream sources:
  - `0auBSQ/OpenTaiko` tag `0.6.0.107` (commit `c8b2e7245a73c8556fe45c17ece4220126cb87ce`)
  - `RedzSoul/RedzSoul-OpenTaiko-Skin` (Moshir-based, 58 Lua scripts, `Modified-DFPKanteiryu-XB.ttf`)
- Completed dependency & P/Invoke audit (`docs/INVESTIGATION.md`)
- Built reproducible `Dockerfile` and Emscripten 3.1.56 native build scripts

## Checkpoint 2 (Completed & Verified in Headless Chrome)
Built and linked `OpenTaiko.Wasm` with **.NET 10.0.405 (`browser-wasm` / `wasm-tools` / Emscripten 3.1.56)** and verified **7/7 subsystems live in headless Chrome** (`allPassed: true`):

| Subsystem | Library / Bridge | Headless Chrome Result |
|---|---|---|
| WebGL2 / GLES3 | `native/webgl2_bridge.c` (`-sFULL_ES3=1 -sMAX_WEBGL_VERSION=2`) | `ok: true` — `OpenGL ES 3.0 (WebGL 2.0 (OpenGL ES 3.0 Chromium))` |
| Lua 5.4 | `lua54.a` (Lua 5.4.7, `ldo_wasm.cpp` C++ EH) | `ok: true` — `"OpenTaiko 0.6.0.107 Lua Lua 5.4"` |
| SQLite 3 | `e_sqlite3.a` (SQLite 3.46.1 + `Microsoft.Data.Sqlite.Core`) | `ok: true` — version `3.46.1`, in-memory CREATE/INSERT/SELECT passed |
| LMDB | `liblmdb.a` (Symas LMDB 0.9.33 + `lmdb_probe.o`) | `ok: true` — `LMDB 0.9.33: (May 21, 2024)`, put/get txn `rc=0` |
| SkiaSharp | `SkiaSharp.NativeAssets.WebAssembly 2.88.8` + `skia_compat.o` | `ok: true` — rendered 64×64 canvas, center pixel `#ffffffff` |
| HarfBuzzSharp | `HarfBuzzSharp.NativeAssets.WebAssembly 7.3.0.2` | `ok: true` — shaped `"太鼓の達人 OpenTaiko"` (`bufferLength: 15`) |
| Web Audio API | `wwwroot/webaudio-bridge.js` | `ok: true` — `AudioContext` initialized (`suspended`, awaiting user gesture) |

### Key Technical Solutions Verified
1. **Lua 5.4 EH**: Wrapped `ldo.c` via `native/ldo_wasm.cpp` (C++ exceptions) so zero `setjmp`/`longjmp` symbols are needed.
2. **SkiaSharp 2.88.8 on Emscripten 3.1.56**: Enabled `WasmEnableExceptionHandling=false` (matching SkiaSharp's Emscripten 3.1.7 JS `invoke_*` ABI) and provided `std::__2::__vector_base_common<true>::__throw_length_error()` via `native/skia_compat.cpp`.
3. **Static P/Invoke naming**: Named static archives `lua54.a` and `e_sqlite3.a` so `KeraLua` and `SQLitePCLRaw.provider.e_sqlite3` resolve directly at link time.
4. **LMDB note**: OpenTaiko 0.6.0.107 uses SQLite (`Saves.db3`) rather than LMDB; `liblmdb.a` is nevertheless compiled from Symas LMDB 0.9.33 and verified live in-browser.

## Remaining Work (Next Checkpoints)
- **Checkpoint 3**: Port `FDK` (`BuildingAsLibrary=true`, `net10.0`) with WebGL2 `IGLContext`, Web Audio API `ISoundDevice`, and DOM Input bridge.
- **Checkpoint 4**: Port `OpenTaiko` (`BuildingAsLibrary=true`, `net10.0`) keeping original C# gameplay/UI code.
- **Checkpoint 5**: Bundle `RedzSoul-OpenTaiko-Skin` + `Databases/` + `Saves.db3` + sample songs into VFS, load `SkinConfig.ini` + Lua scripts + fonts via `Modified-DFPKanteiryu-XB.ttf`, and verify real title/song-select/gameplay rendering in headless Chrome.
- **Checkpoint 6**: Resolve functional parity gaps (audio timing, input latency, Lua 5.4 API compatibility, video fallback disclosure, save persistence to IndexedDB) and update compatibility matrix.
