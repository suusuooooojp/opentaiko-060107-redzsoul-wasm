# Compatibility Matrix — OpenTaiko 0.6.0.107 + RedzSoul Skin (browser-wasm)

| Subsystem / Feature | Status | Details / Notes |
| --- | --- | --- |
| **.NET 10 `browser-wasm` + `wasm-tools` + Emscripten 3.1.56** | ✅ Verified | `net10.0`, `WasmEnableExceptionHandling=false` (matches SkiaSharp 2.88.8 ABI). |
| **FDK (`BuildingAsLibrary=true`)** | ✅ Verified | 60 original `.cs` files + 4 browser bridge files (`WebGL2Context`, `BrowserInputBridge`, `WebAudioHooks`, `WasmM2NTrampolines`), 0 errors. |
| **OpenTaiko 0.6.0.107 (`BuildingAsLibrary=true`)** | ✅ Verified | 246 original `.cs` files, `<Version>0.6.0.107</Version>`, 0 errors, minimal `#if BROWSER` patch (`11 files, +140/-3 lines`). |
| **WebGL2 / GLES 3.0 Bridge** | ✅ Verified | `native/webgl2_bridge.c` + `Silk.NET.OpenGLES` + `WasmM2NTrampolines`. `CTexture.Init()` compiles WebGL2 shaders/VAOs/VBOs live. `CTexture.cs` uses WebGL2 core `glTexParameteri` instead of ES 3.2 `glTexParameterIiv`. |
| **Web Audio API Bridge** | ✅ Verified | `wwwroot/webaudio-bridge.js` + `CSoundDeviceWebAudio`. Synchronous ID allocation with background `decodeAudioData` (`waRegisterAndDecode`) + `pendingPlay` queue. `SoundManager` bypasses `Bass.GetConfig` on browser. |
| **DOM Keyboard Input Bridge** | ✅ Verified | `BrowserInputBridge` maps `KeyboardEvent.code` to `SlimDXKeys.Key` and pushes into `CInputKeyboard`. Verified live with `KeyF`. |
| **SQLite 3.46.1 (`e_sqlite3`)** | ✅ Verified | Built from SQLite 3.46.1 amalgamation with FTS5/JSON1/RTREE/COLUMN_METADATA/SNAPSHOT. Loads OpenTaiko's real `Saves.db3`. |
| **LMDB 0.9.33 (`liblmdb.a`)** | ✅ Verified | Compiled with `-DMDB_USE_ROBUST=0 -DMDB_USE_POSIX_MUTEX=1 -DMDB_DSYNC=O_SYNC`. Self-test passes (`selftestRc: 0`). Note: OpenTaiko 0.6.0.107 itself uses SQLite (`Saves.db3`), not LMDB. |
| **SkiaSharp 2.88.8 (WASM)** | ✅ Verified | Linked from `SkiaSharp.NativeAssets.WebAssembly 2.88.8` with `native/skia_compat.cpp`. |
| **HarfBuzzSharp 7.3.0.2 (WASM)** | ✅ Verified | Linked from `HarfBuzzSharp.NativeAssets.WebAssembly 7.3.0.2`. Verified Japanese UTF-8 text shaping. |
| **Lua 5.4.7 (`liblua54.a`)** | 🟡 Native OK / NLua callbacks pending | Raw `lua54.a` (C++ EH via `ldo_wasm.cpp`) and `KeraLua.Lua.DoString` both execute Lua 5.4.7 live. However, `NLua 1.7.3`'s `Marshal.GetFunctionPointerForDelegate` reverse-P/Invoke callbacks are not emitted for interpreter mode (`wasm_native_to_interp_ftndescs`), so `CLuaScript.cs` and `ScriptBG.cs` are currently guarded under `#if BROWSER`. Next step: native `[UnmanagedCallersOnly]` C dispatcher for full RedzSoul Lua script execution (58 scripts). |
| **RedzSoul-OpenTaiko-Skin VFS Mounting** | ✅ Verified | `scripts/prepare-assets.sh --profile startup` stages 559 files (49.83 MB) including `SkinConfig.ini`, `Fonts/`, `Modules/`, `Graphics/0_Startup`, `1_Title`, `2_Config`, `Databases/`, `Encyclopedia/`, `Lang/(ja,en)`, `Saves.db3`, `BGScriptAPI.lua`, and `Config.ini` into MEMFS under `/opentaiko/`. Loaded live by `OpenTaiko.OpenTaiko`. |
| **Stage Startup (`CStage起動`)** | ✅ Running | All 15 stage constructors + `NamePlate` + `ChangeStage(stageStartup)` pass. Headless Chrome runs 43+ frames with `errors: []`, `Uncaught exceptions: 0`. Full visual rendering of RedzSoul startup/title requires enabling the Lua `[UnmanagedCallersOnly]` bridge (since `ScriptBG` renders the background). |
| **Song List Enumeration (`CEnumSongs`)** | 🟡 Guarded | Background `Thread.Start()` is unsupported in single-threaded browser-wasm; currently marks `DTXEnumState.CompletelyDone` immediately. Next step: async/cooperative frame-sliced enumeration. |
| **LoudnessMetadataScanner** | 🟡 Guarded | Background thread skipped under `#if !BROWSER`. |
| **BinaryFormatter (`songlist.db`)** | ⚠️ Unavailable | Removed in .NET 10; guarded under `#if !BROWSER`. |
| **Video Decoding (FFmpeg)** | ⚠️ Unavailable | Native FFmpeg libraries unavailable in browser-wasm; `CVideoDecoder` warns and returns under `#if BROWSER`. |
| **Discord Rich Presence** | ⚠️ Unavailable | Local IPC sockets unavailable in browser; guarded under `#if !BROWSER`. |
| **HTTP Event Broadcasting (`HttpListener`)** | ⚠️ Unavailable | Local listening sockets unavailable in browser; guarded under `#if !BROWSER`. |
