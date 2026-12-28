namespace FDK;

/// <summary>
/// Runtime hook bridge connecting FDK's CSound / ISoundDevice to the browser's
/// Web Audio API (webaudio-bridge.js) without altering FDK's public API.
/// </summary>
public static class WebAudioHooks {
    public static bool Enabled { get; set; }

    public static Func<double>? GetCurrentTimeMs;
    public static Action<double>? SetMasterVolume;
    public static Action<int, double>? SetGroupVolume;
    public static Func<byte[], int, int>? DecodeAudioSync; // returns soundId (async fill in background if needed)
    public static Func<string, int, int>? LoadSoundFile;   // loads file bytes from MEMFS & schedules decode
    public static Func<int, double>? GetDurationMs;
    public static Func<int, bool, bool, bool>? Play;
    public static Action<int>? Stop;
    public static Action<int>? Pause;
    public static Action<int, double>? SetVolume;
    public static Action<int, double>? SetPan;
    public static Action<int, double>? SetPlaybackRate;
    public static Func<int, double>? GetPositionMs;
    public static Func<int, bool>? IsPlaying;
    public static Action<int>? Dispose;
}

internal sealed class CSoundDeviceWebAudio : ISoundDevice {
    public ESoundDeviceType SoundDeviceType => ESoundDeviceType.Bass; // Keep compatible enum value for OpenTaiko checks
    private int _masterVolume = 100;
    public int nMasterVolume {
        get => _masterVolume;
        set {
            _masterVolume = Math.Clamp(value, 0, 100);
            WebAudioHooks.SetMasterVolume?.Invoke(_masterVolume / 100.0);
        }
    }

    public long OutputDelay => 10;
    public long BufferSize => 256;
    public long ElapsedTimeMs => (long)(WebAudioHooks.GetCurrentTimeMs?.Invoke() ?? 0);
    public double dbElapsedTimeMs => WebAudioHooks.GetCurrentTimeMs?.Invoke() ?? 0;
    public long UpdateSystemTimeMs => ElapsedTimeMs;
    public double dbUpdateSystemTimeMs => dbElapsedTimeMs;
    public CTimer SystemTimer { get; } = new(CTimer.TimerType.MultiMedia);

    public CSound tCreateSound(string strファイル名, ESoundGroup soundGroup) {
        var s = new CSound(soundGroup);
        tCreateSound(strファイル名, s);
        return s;
    }

    public void tCreateSound(string strファイル名, CSound sound) {
        if (WebAudioHooks.LoadSoundFile != null && File.Exists(strファイル名)) {
            int id = WebAudioHooks.LoadSoundFile(strファイル名, (int)sound.SoundGroup);
            sound.WebAudioId = id;
            sound.SetWebAudioDurationMs((int)(WebAudioHooks.GetDurationMs?.Invoke(id) ?? 0));
            sound.strファイル名 = strファイル名;
        }
    }

    public void Dispose() {
        SystemTimer.Dispose();
    }
}
