#!/usr/bin/env python3
"""
Applies minimal, guarded (#if BROWSER) patches to the unmodified OpenTaiko 0.6.0.107
source tree so FDK and OpenTaiko compile as BuildingAsLibrary=true for net10.0
browser-wasm with real WebGL2, Web Audio API, and DOM Keyboard input bridges.

Usage:
    python3 scripts/apply-patches.py [path/to/OpenTaiko-0.6.0.107]
"""
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "OpenTaiko-0.6.0.107"


def patch_file(rel_path: str, replacements: list[tuple[str, str]]) -> None:
    full = os.path.join(ROOT, rel_path)
    with open(full, "r", encoding="utf-8", newline="") as f:
        data = f.read()
    # Normalize CRLF checks by trying exact match first, then CRLF-normalized
    uses_crlf = "\r\n" in data
    norm = data.replace("\r\n", "\n")
    changed = 0
    for old, new in replacements:
        if new in norm:
            continue
        if old not in norm:
            raise RuntimeError(f"[{rel_path}] Pattern not found:\n{old[:200]}")
        norm = norm.replace(old, new, 1)
        changed += 1
    if changed == 0:
        print(f"[patch] {rel_path}: already patched")
        return
    if uses_crlf:
        norm = norm.replace("\n", "\r\n")
    with open(full, "w", encoding="utf-8", newline="") as f:
        f.write(norm)
    print(f"[patch] {rel_path}: applied {changed} change(s)")


# 1. FDK/src/01.Framework/Core/Game.cs
patch_file("FDK/src/01.Framework/Core/Game.cs", [
    (
        "\t\tMainThreadID = Thread.CurrentThread.ManagedThreadId;\n\t\tConfiguration();",
        "\t\tMainThreadID = Thread.CurrentThread.ManagedThreadId;\n\t\tConfiguration();\n#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tViewPortSize = WindowSize;\n\t\t\tViewPortOffset = new Vector2D<int>(0, 0);\n\t\t\treturn;\n\t\t}\n#endif"
    ),
    (
        "\tpublic void Dispose() {\n\t\tWindow_.Dispose();\n\t}",
        "\tpublic void Dispose() {\n\t\tWindow_?.Dispose();\n\t}"
    ),
    (
        "\tpublic void Exit() {\n\t\tWindow_.Close();\n\t}",
        "\tpublic void Exit() {\n\t\tWindow_?.Close();\n\t}"
    ),
    (
        "\tpublic void Window_Load() {",
        "\tpublic void BrowserInit(int width, int height) {\n\t\tWindowSize = new Vector2D<int>(width, height);\n\t\tViewPortSize = new Vector2D<int>(width, height);\n\t\tViewPortOffset = new Vector2D<int>(0, 0);\n\t\tContext = new WebGL2Context(\"#canvas\", true, false);\n\t\tContext.MakeCurrent();\n\t\tGl = GL.GetApi(Context);\n\t\tGl.Enable(GLEnum.Blend);\n\t\tBlendHelper.SetBlend(BlendType.Normal);\n\t\tCTexture.Init();\n\t\tGl.ClearColor(0.0f, 0.0f, 0.0f, 1.0f);\n\t\tGl.Viewport(0, 0, (uint)width, (uint)height);\n\t\tInitialize();\n\t\tLoadContent();\n\t}\n\n\tpublic void BrowserUpdate(double deltaTime, double totalMs) {\n\t\tdbTimeMs = totalMs;\n\t\tTimeMs = (long)totalMs;\n\t\tUpdate();\n\t}\n\n\tpublic void BrowserRender(double deltaTime) {\n\t\tCamera = Matrix4X4<float>.Identity;\n\t\tGl.ClearColor(BorderColor.Red, BorderColor.Green, BorderColor.Blue, BorderColor.Alpha);\n\t\tif (AsyncActions.Count > 0) {\n\t\t\tvar a = AsyncActions[0];\n\t\t\tAsyncActions.RemoveAt(0);\n\t\t\ta?.Invoke();\n\t\t}\n\t\tGl.Clear(ClearBufferMask.ColorBufferBit | ClearBufferMask.DepthBufferBit);\n\t\tDraw();\n\t}\n\n\tpublic void Window_Load() {"
    ),
])

# 2. FDK/src/02.Input/CInputKeyboard.cs
patch_file("FDK/src/02.Input/CInputKeyboard.cs", [
    (
        "public class CInputKeyboard : CInputButtonsBase, IInputDevice, IDisposable {\n\tpublic CInputKeyboard(IKeyboard keyboard) : base(144) {",
        "public class CInputKeyboard : CInputButtonsBase, IInputDevice, IDisposable {\n\tprivate CInputKeyboard() : base(144) {\n\t\tthis.CurrentType = InputDeviceType.Keyboard;\n\t\tthis.GUID = \"browser-keyboard\";\n\t\tthis.ID = 0;\n\t\tthis.Name = \"Browser DOM Keyboard\";\n\t}\n\n\tpublic static CInputKeyboard CreateBrowserKeyboard() => new CInputKeyboard();\n\n\tpublic void PushBrowserKey(SlimDXKeys.Key keyNum, bool pressed) {\n\t\tif ((int)keyNum >= this.ButtonStates.Length || keyNum == SlimDXKeys.Key.Unknown) return;\n\t\tif (pressed) base.ButtonDown((int)keyNum);\n\t\telse base.ButtonUp((int)keyNum);\n\t}\n\n\tpublic CInputKeyboard(IKeyboard keyboard) : base(144) {"
    ),
])

# 3. FDK/src/02.Input/CInputManager.cs
patch_file("FDK/src/02.Input/CInputManager.cs", [
    (
        "\tpublic void Initialize(IWindow window, bool useBufferedInput, bool bUseMidiIn, float controller_deadzone) {\n\t\tContext = window.CreateInput();",
        "\tpublic void Initialize(IWindow window, bool useBufferedInput, bool bUseMidiIn, float controller_deadzone) {\n#if BROWSER\n\t\tif (OperatingSystem.IsBrowser() || window == null) {\n\t\t\tthis.InputDevices = new List<IInputDevice>(2);\n\t\t\tvar kb = CInputKeyboard.CreateBrowserKeyboard();\n\t\t\tBrowserInputBridge.OnKeyInput = (k, p) => kb.PushBrowserKey(k, p);\n\t\t\tthis.InputDevices.Add(kb);\n\t\t\tDeadzone = controller_deadzone;\n\t\t\tTrace.TraceInformation(\"Browser DOM Input initialized (1 device).\");\n\t\t\treturn;\n\t\t}\n#endif\n\t\tContext = window.CreateInput();"
    ),
])

# 4. FDK/src/03.Sound/CSound.cs
patch_file("FDK/src/03.Sound/CSound.cs", [
    (
        "\tpublic readonly ESoundGroup SoundGroup;",
        "\tpublic readonly ESoundGroup SoundGroup;\n\tinternal int WebAudioId = -1;\n\tinternal string strファイル名 = \"\";\n\tinternal void SetWebAudioDurationMs(int ms) { this.TotalPlayTime = ms; }"
    ),
    (
        "\tpublic void PlayStart() {\n\t\ttSetPositonToBegin();",
        "\tpublic void PlayStart() {\n\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) { WebAudioHooks.Play?.Invoke(WebAudioId, true, false); return; }\n\t\ttSetPositonToBegin();"
    ),
    (
        "\tpublic void PlayStart(bool looped) {\n\t\tif (IsBassSound) {",
        "\tpublic void PlayStart(bool looped) {\n\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) { WebAudioHooks.Play?.Invoke(WebAudioId, true, looped); return; }\n\t\tif (IsBassSound) {"
    ),
    (
        "\tpublic void Stop() {\n\t\ttStopSound();",
        "\tpublic void Stop() {\n\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) { WebAudioHooks.Stop?.Invoke(WebAudioId); return; }\n\t\ttStopSound();"
    ),
    (
        "\tpublic void Pause() {\n\t\ttStopSound(true);",
        "\tpublic void Pause() {\n\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) { WebAudioHooks.Pause?.Invoke(WebAudioId); this.PauseCount++; return; }\n\t\ttStopSound(true);"
    ),
    (
        "\tpublic bool IsPlaying {\n\t\tget {",
        "\tpublic bool IsPlaying {\n\t\tget {\n\t\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) return WebAudioHooks.IsPlaying?.Invoke(WebAudioId) ?? false;"
    ),
    (
        "\tpublic void tPlaySound() {\n\t\ttPlaySound(false);",
        "\tpublic void tPlaySound() {\n\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) { WebAudioHooks.Play?.Invoke(WebAudioId, false, false); return; }\n\t\ttPlaySound(false);"
    ),
    (
        "\tpublic void tStopSound() {\n\t\ttStopSound(false);",
        "\tpublic void tStopSound() {\n\t\tif (WebAudioHooks.Enabled && WebAudioId > 0) { WebAudioHooks.Stop?.Invoke(WebAudioId); return; }\n\t\ttStopSound(false);"
    ),
])

# 5. FDK/src/03.Sound/SoundManager.cs
patch_file("FDK/src/03.Sound/SoundManager.cs", [
    (
        "\t\t\tTrace.TraceInformation(\"BASS_CONFIG_UpdatePeriod=\" + Bass.GetConfig(Configuration.UpdatePeriod));\n\t\t\tTrace.TraceInformation(\"BASS_CONFIG_UpdateThreads=\" + Bass.GetConfig(Configuration.UpdateThreads));",
        "#if !BROWSER\n\t\t\tTrace.TraceInformation(\"BASS_CONFIG_UpdatePeriod=\" + Bass.GetConfig(Configuration.UpdatePeriod));\n\t\t\tTrace.TraceInformation(\"BASS_CONFIG_UpdateThreads=\" + Bass.GetConfig(Configuration.UpdateThreads));\n#endif"
    ),
    (
        "\t\t\t\tSoundDevice = new CSoundDeviceBASS(SoundDelayBASS, SoundUpdatePeriodBASS);",
        "#if BROWSER\n\t\t\t\tif (OperatingSystem.IsBrowser() || WebAudioHooks.Enabled) {\n\t\t\t\t\tSoundDevice = new CSoundDeviceWebAudio();\n\t\t\t\t\tSoundDeviceType = ESoundDeviceType.Bass;\n\t\t\t\t\tbreak;\n\t\t\t\t}\n#endif\n\t\t\t\tSoundDevice = new CSoundDeviceBASS(SoundDelayBASS, SoundUpdatePeriodBASS);"
    ),
])

# 6. FDK/src/04.Graphics/CTexture.cs (use WebGL2 core glTexParameteri instead of ES 3.2 glTexParameterIiv)
patch_file("FDK/src/04.Graphics/CTexture.cs", [
    (
        "\t\tGame.Gl.TexParameterI(GLEnum.Texture2D, GLEnum.TextureMinFilter, (int)TextureMinFilter.Nearest); //この場合は補完しない\n\t\tGame.Gl.TexParameterI(GLEnum.Texture2D, GLEnum.TextureMagFilter, (int)TextureMinFilter.Nearest);",
        "#if BROWSER\n\t\tGame.Gl.TexParameter(GLEnum.Texture2D, GLEnum.TextureMinFilter, (int)TextureMinFilter.Nearest); // WebGL2 core\n\t\tGame.Gl.TexParameter(GLEnum.Texture2D, GLEnum.TextureMagFilter, (int)TextureMinFilter.Nearest);\n#else\n\t\tGame.Gl.TexParameterI(GLEnum.Texture2D, GLEnum.TextureMinFilter, (int)TextureMinFilter.Nearest); //この場合は補完しない\n\t\tGame.Gl.TexParameterI(GLEnum.Texture2D, GLEnum.TextureMagFilter, (int)TextureMinFilter.Nearest);\n#endif"
    ),
])

# 7. FDK/src/04.Graphics/CVideoDecoder.cs
patch_file("FDK/src/04.Graphics/CVideoDecoder.cs", [
    (
        "\tpublic CVideoDecoder(string filename) {\n\t\tif (!File.Exists(filename))",
        "\tpublic CVideoDecoder(string filename) {\n#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tTrace.TraceWarning(\"Video decoding (FFmpeg) is unavailable in browser-wasm: \" + filename);\n\t\t\treturn;\n\t\t}\n#endif\n\t\tif (!File.Exists(filename))"
    ),
])

# 8. OpenTaiko/src/Common/OpenTaiko.cs (browser-wasm guards)
patch_file("OpenTaiko/src/Common/OpenTaiko.cs", [
    (
        "\t\t\tswitch (OpenTaiko.ConfigIni.nSoundDeviceType) {",
        "#if BROWSER\n\t\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\t\tsoundDeviceType = ESoundDeviceType.Bass;\n\t\t\t} else\n#endif\n\t\t\tswitch (OpenTaiko.ConfigIni.nSoundDeviceType) {"
    ),
    (
        "\t\t\t\tLoudnessMetadataScanner.StartBackgroundScanning();",
        "#if !BROWSER\n\t\t\t\tLoudnessMetadataScanner.StartBackgroundScanning();\n#endif"
    ),
    (
        "\t\t\tShowWindowTitle();",
        "#if !BROWSER\n\t\t\tShowWindowTitle();\n#endif"
    ),
    (
        "\t\t\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\t\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\t\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);",
        "#if !BROWSER\n\t\t\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\t\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\t\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);\n#endif"
    ),
    (
        "\t\t#region [ Discord Rpc initialisation]\n\t\tDiscordClient = new DiscordRpcClient(\"939341030141096007\");\n\t\tDiscordClient?.Initialize();\n\t\tStartupTime = DateTime.UtcNow;\n\t\tDiscordClient?.SetPresence(new RichPresence() {\n\t\t\tDetails = \"\",\n\t\t\tState = \"Startup\",\n\t\t\tTimestamps = new Timestamps(OpenTaiko.StartupTime),\n\t\t\tAssets = new Assets() {\n\t\t\t\tLargeImageKey = OpenTaiko.LargeImageKey,\n\t\t\t\tLargeImageText = OpenTaiko.LargeImageText,\n\t\t\t}\n\t\t});\n\t\t#endregion\n\n\t\t// Set up the HTTP server.\n\t\tOpenTaiko.HttpEventReporter = new HttpEventReporter(\"localhost\", OpenTaiko.ConfigIni.nGameEventBroadcastingPort);\n\t\tif (OpenTaiko.ConfigIni.bEnableGameEventBroadcasting)\n\t\t\tOpenTaiko.HttpEventReporter.StartListening();",
        "\t\t#region [ Discord Rpc initialisation]\n\t\tStartupTime = DateTime.UtcNow;\n#if !BROWSER\n\t\tDiscordClient = new DiscordRpcClient(\"939341030141096007\");\n\t\tDiscordClient?.Initialize();\n\t\tDiscordClient?.SetPresence(new RichPresence() {\n\t\t\tDetails = \"\",\n\t\t\tState = \"Startup\",\n\t\t\tTimestamps = new Timestamps(OpenTaiko.StartupTime),\n\t\t\tAssets = new Assets() {\n\t\t\t\tLargeImageKey = OpenTaiko.LargeImageKey,\n\t\t\t\tLargeImageText = OpenTaiko.LargeImageText,\n\t\t\t}\n\t\t});\n#endif\n\t\t#endregion\n\n#if !BROWSER\n\t\t// Set up the HTTP server.\n\t\tOpenTaiko.HttpEventReporter = new HttpEventReporter(\"localhost\", OpenTaiko.ConfigIni.nGameEventBroadcastingPort);\n\t\tif (OpenTaiko.ConfigIni.bEnableGameEventBroadcasting)\n\t\t\tOpenTaiko.HttpEventReporter.StartListening();\n#endif"
    ),
])

# 9. OpenTaiko/src/Stages/02.Title/CEnumSongs.cs (skip BinaryFormatter & Thread.Start on single-threaded browser-wasm)
patch_file("OpenTaiko/src/Stages/02.Title/CEnumSongs.cs", [
    (
        "\t\tthis.thDTXFileEnumerate = new Thread(new ThreadStart(this.t曲リストの構築1));\n\t\tthis.thDTXFileEnumerate.Name = \"曲リストの構築\";\n\t\tthis.thDTXFileEnumerate.IsBackground = true;\n\t\tthis.thDTXFileEnumerate.Start();",
        "#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tthis.state = DTXEnumState.CompletelyDone;\n\t\t\treturn;\n\t\t}\n#endif\n\t\tthis.thDTXFileEnumerate = new Thread(new ThreadStart(this.t曲リストの構築1));\n\t\tthis.thDTXFileEnumerate.Name = \"曲リストの構築\";\n\t\tthis.thDTXFileEnumerate.IsBackground = true;\n\t\tthis.thDTXFileEnumerate.Start();"
    ),
    (
        "\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);",
        "#if !BROWSER\n\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);\n#endif"
    ),
    (
        "\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\tusing Stream songlistdb = File.OpenRead($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\tthis.Songs管理.listSongsDB = (Dictionary<string, CSongListNode>)songlistdb_.Deserialize(songlistdb);",
        "#if !BROWSER\n\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\tusing Stream songlistdb = File.OpenRead($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\tthis.Songs管理.listSongsDB = (Dictionary<string, CSongListNode>)songlistdb_.Deserialize(songlistdb);\n#endif"
    ),
])

# 10. OpenTaiko/src/Lua/CLuaScript.cs (guard NLua reverse-P/Invoke in browser-wasm interp mode until UnmanagedCallersOnly bridge lands)
patch_file("OpenTaiko/src/Lua/CLuaScript.cs", [
    (
        "\tprotected object[]? RunLuaCode(NamedLuaFunction luaFunction, params object[] args) {\n\t\ttry {",
        "\tprotected object[]? RunLuaCode(NamedLuaFunction luaFunction, params object[] args) {\n#if BROWSER\n\t\tif (LuaScript == null) return null;\n#endif\n\t\ttry {"
    ),
    (
        "\t\tLuaScript = new Lua();\n\t\tLuaScript.LoadCLRPackage();\n\t\tLuaScript.State.Encoding = Encoding.UTF8;\n\t\tLuaSecurity.Secure(LuaScript);",
        "#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tTrace.TraceWarning(\"[wasm] NLua reverse-P/Invoke unavailable in interp mode; skipping NLua binding for \" + strDir);\n\t\t\treturn;\n\t\t}\n#endif\n\t\tLuaScript = new Lua();\n\t\tLuaScript.LoadCLRPackage();\n\t\tLuaScript.State.Encoding = Encoding.UTF8;\n\t\tLuaSecurity.Secure(LuaScript);"
    ),
])

# 11. OpenTaiko/src/Stages/07.Game/Taiko/ScriptBG.cs (real Lua 5.4.7 + UnmanagedCallersOnly bridge)
patch_file("OpenTaiko/src/Stages/07.Game/Taiko/ScriptBG.cs", [
    (
        "\tprotected Lua LuaScript;",
        "\tprotected Lua LuaScript;\n#if BROWSER\n\tprivate BrowserLuaBG? _browserLua;\n#endif"
    ),
    (
        "\t\tLuaScript = new Lua();",
        "#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tvar api = File.Exists(\"BGScriptAPI.lua\") ? File.ReadAllText(\"BGScriptAPI.lua\", Encoding.UTF8) : \"\";\n\t\t\tvar src = File.ReadAllText(filePath, Encoding.UTF8);\n\t\t\t_browserLua = new BrowserLuaBG(new ScriptBGFunc(Textures, Path.GetDirectoryName(filePath) ?? \"\"), api + \"\\n\" + src, this.FilePathShort);\n\t\t\treturn;\n\t\t}\n#endif\n\t\tLuaScript = new Lua();"
    ),
    (
        "return LuaScript != null;",
        "return LuaScript != null || (_browserLua?.IsValid ?? false);"
    ),
    (
        "\t\tLuaScript?.Dispose();",
        "\t\tLuaScript?.Dispose();\n#if BROWSER\n\t\t_browserLua?.Dispose();\n\t\t_browserLua = null;\n#endif"
    ),
    (
        "\tpublic void Init() {\n\t\tif (LuaScript == null) return;",
        "\tpublic void Init() {\n#if BROWSER\n\t\tif (_browserLua != null) {\n\t\t\t_browserLua.SetConstValues(OpenTaiko.ConfigIni.nPlayerCount, OpenTaiko.P1IsBlue(), OpenTaiko.ConfigIni.sLang, OpenTaiko.ConfigIni.SimpleMode);\n\t\t\t_browserLua.UpdateValues(OpenTaiko.FPS.DeltaTime, OpenTaiko.FPS.NowFPS);\n\t\t\t_browserLua.CallGlobal(\"init\");\n\t\t\treturn;\n\t\t}\n#endif\n\t\tif (LuaScript == null) return;"
    ),
    (
        "\tpublic void Update() {\n\t\tif (LuaScript == null) return;",
        "\tpublic void Update() {\n#if BROWSER\n\t\tif (_browserLua != null) {\n\t\t\t_browserLua.UpdateValues(OpenTaiko.FPS.DeltaTime, OpenTaiko.FPS.NowFPS);\n\t\t\t_browserLua.CallGlobal(\"update\");\n\t\t\treturn;\n\t\t}\n#endif\n\t\tif (LuaScript == null) return;"
    ),
    (
        "\tpublic void Draw() => RunLuaCode(LuaDraw);",
        "\tpublic void Draw() {\n#if BROWSER\n\t\tif (_browserLua != null) { _browserLua.CallGlobal(\"draw\"); return; }\n#endif\n\t\tRunLuaCode(LuaDraw);\n\t}"
    ),
])
