#!/usr/bin/env python3
"""Applies minimal, idempotent #if BROWSER compatibility patches to OpenTaiko 0.6.0.107."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "OpenTaiko-0.6.0.107")

def patch_file(rel: str, replacements: list[tuple[str, str]]):
    p = ROOT / rel
    text = p.read_text(encoding="utf-8")
    orig = text
    changed = 0
    for old, new in replacements:
        if new in text:
            continue
        if old not in text:
            print(f"[warn] Pattern not found in {rel}: {old[:60]!r}")
            continue
        text = text.replace(old, new, 1)
        changed += 1
    if text != orig:
        p.write_text(text, encoding="utf-8")
        print(f"[patch] {rel}: applied {changed} change(s)")
    else:
        print(f"[patch] {rel}: already patched")

# 1. FDK/src/01.Framework/Core/Game.cs
patch_file("FDK/src/01.Framework/Core/Game.cs", [
    (
        "\t\tMainThreadID = Thread.CurrentThread.ManagedThreadId;\n\t\tConfiguration();",
        "\t\tMainThreadID = Thread.CurrentThread.ManagedThreadId;\n\t\tConfiguration();\n#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tViewPortSize = WindowSize;\n\t\t\tViewPortOffset = new Vector2D<int>(0, 0);\n\t\t\treturn;\n\t\t}\n#endif"
    ),
    (
        "\tpublic void Window_Load() {\n\t\tWindow_.SetWindowIcon(new ReadOnlySpan<RawImage>(GetIconData(strIconFileName)));",
        "\tpublic void BrowserInit(int width, int height) {\n\t\tWindowSize = new Vector2D<int>(width, height);\n\t\tViewPortSize = new Vector2D<int>(width, height);\n\t\tViewPortOffset = new Vector2D<int>(0, 0);\n\t\tContext = new WebGL2Context(\"#canvas\", true, false);\n\t\tContext.MakeCurrent();\n\t\tGl = GL.GetApi(Context);\n\t\tGl.Enable(GLEnum.Blend);\n\t\tBlendHelper.SetBlend(BlendType.Normal);\n\t\tCTexture.Init();\n\t\tGl.ClearColor(0.0f, 0.0f, 0.0f, 1.0f);\n\t\tGl.Viewport(0, 0, (uint)width, (uint)height);\n\t\tInitialize();\n\t\tLoadContent();\n\t}\n\n\tpublic void BrowserUpdate(double deltaTime, double totalMs) {\n\t\tdbTimeMs = totalMs;\n\t\tTimeMs = (long)totalMs;\n\t\tUpdate();\n\t}\n\n\tpublic void BrowserRender(double deltaTime) {\n\t\tCamera = Matrix4X4<float>.Identity;\n\t\tGl.ClearColor(BorderColor.Red, BorderColor.Green, BorderColor.Blue, BorderColor.Alpha);\n\t\tif (AsyncActions.Count > 0) {\n\t\t\tvar a = AsyncActions[0];\n\t\t\tAsyncActions.RemoveAt(0);\n\t\t\ta?.Invoke();\n\t\t}\n\t\tGl.Clear(ClearBufferMask.ColorBufferBit | ClearBufferMask.DepthBufferBit);\n\t\tDraw();\n\t}\n\n\tpublic void Window_Load() {\n\t\tWindow_.SetWindowIcon(new ReadOnlySpan<RawImage>(GetIconData(strIconFileName)));"
    ),
    (
        "\tpublic void Exit() {\n\t\tWindow_.Close();\n\t}",
        "\tpublic void Exit() {\n\t\tWindow_?.Close();\n\t}"
    ),
    (
        "\tpublic void Dispose() {\n\t\tWindow_.Dispose();\n\t}",
        "\tpublic void Dispose() {\n\t\tWindow_?.Dispose();\n\t}"
    ),
])

# 2. FDK/src/02.Input/CInputKeyboard.cs
patch_file("FDK/src/02.Input/CInputKeyboard.cs", [
    (
        "\tpublic CInputKeyboard(IKeyboard keyboard) : base(144) {",
        "\tprivate CInputKeyboard() : base(144) {\n\t\tthis.CurrentType = InputDeviceType.Keyboard;\n\t\tthis.GUID = \"browser-keyboard\";\n\t\tthis.ID = 0;\n\t\tthis.Name = \"Browser DOM Keyboard\";\n\t}\n\n\tpublic static CInputKeyboard CreateBrowserKeyboard() => new CInputKeyboard();\n\n\tpublic void PushBrowserKey(SlimDXKeys.Key keyNum, bool pressed) {\n\t\tif ((int)keyNum >= this.ButtonStates.Length || keyNum == SlimDXKeys.Key.Unknown) return;\n\t\tif (pressed) base.ButtonDown((int)keyNum);\n\t\telse base.ButtonUp((int)keyNum);\n\t}\n\n\tpublic CInputKeyboard(IKeyboard keyboard) : base(144) {"
    ),
])

# 3. FDK/src/02.Input/CInputManager.cs
patch_file("FDK/src/02.Input/CInputManager.cs", [
    (
        "\tpublic void Initialize(IWindow window, bool useBufferedInput, bool bUseMidiIn, float controller_deadzone) {",
        "\tpublic void Initialize(IWindow window, bool useBufferedInput, bool bUseMidiIn, float controller_deadzone) {\n#if BROWSER\n\t\tif (OperatingSystem.IsBrowser() || window == null) {\n\t\t\tthis.InputDevices = new List<IInputDevice>(2);\n\t\t\tvar kb = CInputKeyboard.CreateBrowserKeyboard();\n\t\t\tBrowserInputBridge.OnKeyInput = (k, p) => kb.PushBrowserKey(k, p);\n\t\t\tthis.InputDevices.Add(kb);\n\t\t\tDeadzone = controller_deadzone;\n\t\t\tTrace.TraceInformation(\"Browser DOM Input initialized (1 device).\");\n\t\t\treturn;\n\t\t}\n#endif"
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
        "\t\t\t\tSoundDevice = new CSoundDeviceBASS(SoundDelayBASS, SoundUpdatePeriodBASS);",
        "#if BROWSER\n\t\t\t\tif (OperatingSystem.IsBrowser() || WebAudioHooks.Enabled) {\n\t\t\t\t\tSoundDevice = new CSoundDeviceWebAudio();\n\t\t\t\t\tSoundDeviceType = ESoundDeviceType.Bass;\n\t\t\t\t\tbreak;\n\t\t\t\t}\n#endif\n\t\t\t\tSoundDevice = new CSoundDeviceBASS(SoundDelayBASS, SoundUpdatePeriodBASS);"
    ),
])

# 6. FDK/src/04.Graphics/CVideoDecoder.cs
patch_file("FDK/src/04.Graphics/CVideoDecoder.cs", [
    (
        "\tpublic CVideoDecoder(string filename) {\n\t\tif (!File.Exists(filename))",
        "\tpublic CVideoDecoder(string filename) {\n#if BROWSER\n\t\tif (OperatingSystem.IsBrowser()) {\n\t\t\tTrace.TraceWarning(\"Video decoding (FFmpeg) is unavailable in browser-wasm: \" + filename);\n\t\t\treturn;\n\t\t}\n#endif\n\t\tif (!File.Exists(filename))"
    ),
])

# 7. OpenTaiko/src/Common/OpenTaiko.cs (skip BinaryFormatter, DiscordRPC, HttpListener on browser-wasm)
patch_file("OpenTaiko/src/Common/OpenTaiko.cs", [
    (
        "\t\t\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\t\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\t\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);",
        "#if !BROWSER\n\t\t\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\t\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\t\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);\n#endif"
    ),
    (
        "\t\t#region [ Discord Rpc initialisation]\n\t\tDiscordClient = new DiscordRpcClient(\"939341030141096007\");\n\t\tDiscordClient?.Initialize();\n\t\tStartupTime = DateTime.UtcNow;\n\t\tDiscordClient?.SetPresence(new RichPresence() {\n\t\t\tDetails = \"\",\n\t\t\tState = \"Startup\",\n\t\t\tTimestamps = new Timestamps(OpenTaiko.StartupTime),\n\t\t\tAssets = new Assets() {\n\t\t\t\tLargeImageKey = OpenTaiko.LargeImageKey,\n\t\t\t\tLargeImageText = OpenTaiko.LargeImageText,\n\t\t\t}\n\t\t});\n\t\t#endregion\n\n\t\t// Set up the HTTP server.\n\t\tOpenTaiko.HttpEventReporter = new HttpEventReporter(\"localhost\", OpenTaiko.ConfigIni.nGameEventBroadcastingPort);\n\t\tif (OpenTaiko.ConfigIni.bEnableGameEventBroadcasting)\n\t\t\tOpenTaiko.HttpEventReporter.StartListening();",
        "\t\t#region [ Discord Rpc initialisation]\n\t\tStartupTime = DateTime.UtcNow;\n#if !BROWSER\n\t\tDiscordClient = new DiscordRpcClient(\"939341030141096007\");\n\t\tDiscordClient?.Initialize();\n\t\tDiscordClient?.SetPresence(new RichPresence() {\n\t\t\tDetails = \"\",\n\t\t\tState = \"Startup\",\n\t\t\tTimestamps = new Timestamps(OpenTaiko.StartupTime),\n\t\t\tAssets = new Assets() {\n\t\t\t\tLargeImageKey = OpenTaiko.LargeImageKey,\n\t\t\t\tLargeImageText = OpenTaiko.LargeImageText,\n\t\t\t}\n\t\t});\n#endif\n\t\t#endregion\n\n#if !BROWSER\n\t\t// Set up the HTTP server.\n\t\tOpenTaiko.HttpEventReporter = new HttpEventReporter(\"localhost\", OpenTaiko.ConfigIni.nGameEventBroadcastingPort);\n\t\tif (OpenTaiko.ConfigIni.bEnableGameEventBroadcasting)\n\t\t\tOpenTaiko.HttpEventReporter.StartListening();\n#endif"
    ),
])

# 8. OpenTaiko/src/Stages/02.Title/CEnumSongs.cs (skip BinaryFormatter on net10.0 browser)
patch_file("OpenTaiko/src/Stages/02.Title/CEnumSongs.cs", [
    (
        "\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);",
        "#if !BROWSER\n\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\tusing Stream songlistdb = File.OpenWrite($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\tsonglistdb_.Serialize(songlistdb, Songs管理.listSongsDB);\n#endif"
    ),
    (
        "\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\tusing Stream songlistdb = File.OpenRead($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\tthis.Songs管理.listSongsDB = (Dictionary<string, CSongListNode>)songlistdb_.Deserialize(songlistdb);",
        "#if !BROWSER\n\t\t\t\tBinaryFormatter songlistdb_ = new BinaryFormatter();\n\t\t\t\tusing Stream songlistdb = File.OpenRead($\"{OpenTaiko.strEXEのあるフォルダ}songlist.db\");\n\t\t\t\tthis.Songs管理.listSongsDB = (Dictionary<string, CSongListNode>)songlistdb_.Deserialize(songlistdb);\n#endif"
    ),
])
