# Investigation Report: OpenTaiko 0.6.0.107 + RedzSoul Skin → WebAssembly

## 1. Upstream Sources
- **OpenTaiko**: `https://github.com/0auBSQ/OpenTaiko` tag `0.6.0.107` (commit `c8b2e7245a73c8556fe45c17ece4220126cb87ce`)
  - Note: upstream `OpenTaiko/OpenTaiko.csproj` still specifies `<Version>0.6.0.106</Version>` on tag `0.6.0.107`.
- **RedzSoul Skin (Moshir-based)**: `https://github.com/RedzSoul/RedzSoul-OpenTaiko-Skin` (fork of `MoshirMoshir/Moshir-OpenTaiko-Skin`)
  - `SkinConfig.ini`: `Name=RedzSoul-OpenTaiko-Skin`, `Version=0.1.1`, `Resolution=1920,1080`
  - Font: `Fonts/Modified-DFPKanteiryu-XB.ttf`
  - Contains **58 Lua scripts** under `System/RedzSoul-OpenTaiko-Skin/Graphics/`
  - Size: ~224 MB (`System/RedzSoul-OpenTaiko-Skin`), ~154 MB (`Global`)

## 2. Build Toolchain
- **.NET SDK**: `10.0.405`
- **Workload**: `wasm-tools`
  - `Microsoft.NET.Sdk.WebAssembly.Pack 10.0.16`
  - `Microsoft.NETCore.App.Runtime.Mono.browser-wasm 10.0.16`
  - `Microsoft.NET.Runtime.Emscripten.3.1.56.Sdk.linux-x64 10.0.16` (Emscripten **3.1.56**)
  - `Microsoft.NET.Runtime.Emscripten.3.1.56.Cache.linux-x64 10.0.16`
  - `Microsoft.NET.Runtime.Emscripten.3.1.56.Node.linux-x64 10.0.16`

## 3. Dependency Analysis
### FDK (`FDK/FDK.csproj`, 60 C# files)
| Dependency | Version | WASM Strategy |
|---|---|---|
| `managed-midi` | 1.10.1 | Keep managed library (Web MIDI optional later) |
| `ReadJEnc` | 1.3.1.2 | Managed pure C# (needed for Shift-JIS `SkinConfig.ini` & `.tja`) |
| `Silk.NET.OpenGLES` | 2.21.0 | Keep API; back `IGLContext` with Emscripten WebGL2 (GLES3) bridge |
| `Silk.NET.Windowing` / `Input` | 2.21.0 | Replace desktop GLFW/SDL window & thread loop on `browser-wasm` with browser `requestAnimationFrame` + DOM Input bridge |
| `ImGui.NET` | 1.89.9.3 | Optional / disabled in Release WASM build (debug window) |
| `ManagedBass` (+ Mix/Fx/Wasapi/Asio) | 3.1.1 | Back `CSound` / `CSoundDeviceBASS` with Web Audio API bridge (`AudioContext`) |
| `SkiaSharp` | 2.88.8 | `SkiaSharp.NativeAssets.WebAssembly 2.88.8` |
| `HarfBuzzSharp` | — | `HarfBuzzSharp.NativeAssets.WebAssembly 7.3.0.2` |
| `FFmpeg.AutoGen` | 5.1.1 | Graceful degradation on WASM (movie decoding not bundled in native FFmpeg DLLs) |

### OpenTaiko (`OpenTaiko/OpenTaiko.csproj`, 246 C# files)
| Dependency | Version | WASM Strategy |
|---|---|---|
| `Microsoft.Data.Sqlite.Core` | 8.0.10 | Native `libe_sqlite3.a` compiled with Emscripten 3.1.56 |
| `Microsoft.EntityFrameworkCore.Sqlite` | 8.0.10 | Backed by native `libe_sqlite3.a` |
| `NLua` / `KeraLua` | 1.7.3 | Native `liblua54.a` compiled from Lua 5.4.7 with Emscripten 3.1.56 |
| `LMDB` | — | Not directly referenced by OpenTaiko 0.6.0.107 (which uses SQLite `Saves.db3`), but **native `liblmdb.a` is built & linked with Emscripten 3.1.56** per project spec |
| `Newtonsoft.Json` | 13.0.3 | Managed |
| `SevenZip` | 19.0.0 | Managed |
| `DiscordRichPresence` | 1.2.1.24 | No-op / unavailable in browser sandbox (no local Discord IPC pipe) |
| `System.Text.Json` | 8.0.5 | Managed |

## 4. Key Native P/Invokes Identified
1. `FDK/src/01.Framework/Rendering/Angle/Egl.cs` — `libEGL` (replaced on WASM by WebGL2 context bridge)
2. `OpenTaiko/src/Common/Program.cs` — `kernel32` `LoadLibrary`/`FreeLibrary` (Windows-only)
3. `KeraLua` → `lua54` (resolved via static native link `liblua54.a`)
4. `SQLitePCLRaw` → `e_sqlite3` (resolved via static native link `libe_sqlite3.a`)
5. `ManagedBass` → `bass`/`bassmix`/`bass_fx` (routed to Web Audio API bridge on WASM)
