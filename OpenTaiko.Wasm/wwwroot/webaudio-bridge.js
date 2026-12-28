// Real Web Audio API bridge for OpenTaiko 0.6.0.107 WASM
// Replaces ManagedBass/WASAPI/ASIO native audio on browser-wasm.

const state = {
  ctx: null,
  masterGain: null,
  groupGains: new Map(), // ESoundGroup -> GainNode
  buffers: new Map(),    // soundId -> AudioBuffer
  sources: new Map(),    // soundId -> { source, gain, panner, startedAt, pauseOffset, rate, loop, playing, paused, volume, pan, group }
  nextId: 1,
  masterVolume: 1.0,
};

function ensureContext() {
  if (!state.ctx) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) {
      throw new Error("Web Audio API is not supported in this browser.");
    }
    state.ctx = new AudioCtx({ latencyHint: "interactive" });
    state.masterGain = state.ctx.createGain();
    state.masterGain.gain.value = state.masterVolume;
    state.masterGain.connect(state.ctx.destination);
  }
  return state.ctx;
}

function getGroupGain(groupId) {
  const ctx = ensureContext();
  if (!state.groupGains.has(groupId)) {
    const g = ctx.createGain();
    g.gain.value = 1.0;
    g.connect(state.masterGain);
    state.groupGains.set(groupId, g);
  }
  return state.groupGains.get(groupId);
}

export function waInit() {
  const ctx = ensureContext();
  const unlock = () => {
    if (ctx.state === "suspended") {
      ctx.resume().catch(() => {});
    }
  };
  window.addEventListener("pointerdown", unlock, { passive: true });
  window.addEventListener("keydown", unlock, { passive: true });
  return {
    sampleRate: ctx.sampleRate,
    state: ctx.state,
    baseLatencyMs: (ctx.baseLatency || 0) * 1000,
  };
}

export function waGetState() {
  return state.ctx ? state.ctx.state : "uninitialized";
}

export function waGetCurrentTimeMs() {
  if (!state.ctx) return 0;
  return state.ctx.currentTime * 1000.0;
}

export function waSetMasterVolume(vol) {
  state.masterVolume = Math.max(0, Math.min(2, vol));
  if (state.masterGain) {
    state.masterGain.gain.value = state.masterVolume;
  }
}

export function waSetGroupVolume(groupId, vol) {
  const g = getGroupGain(groupId);
  g.gain.value = Math.max(0, Math.min(2, vol));
}

export async function waDecodeAudio(bytes, groupId = 0) {
  const ctx = ensureContext();
  // Copy into a standalone ArrayBuffer because decodeAudioData detaches the buffer
  const copy = new Uint8Array(bytes.length);
  copy.set(bytes);
  const buffer = await ctx.decodeAudioData(copy.buffer);
  const id = state.nextId++;
  state.buffers.set(id, buffer);
  state.sources.set(id, {
    source: null,
    gain: null,
    panner: null,
    startedAt: 0,
    pauseOffset: 0,
    rate: 1.0,
    loop: false,
    playing: false,
    paused: false,
    volume: 1.0,
    pan: 0.0,
    group: groupId,
  });
  return id;
}

export function waGetDurationMs(id) {
  const buf = state.buffers.get(id);
  return buf ? buf.duration * 1000.0 : 0;
}

export function waPlay(id, fromStart = true, loop = false) {
  const ctx = ensureContext();
  const buf = state.buffers.get(id);
  const entry = state.sources.get(id);
  if (!buf || !entry) return false;

  if (ctx.state === "suspended") {
    ctx.resume().catch(() => {});
  }

  if (entry.source) {
    try { entry.source.stop(); } catch (_) {}
    try { entry.source.disconnect(); } catch (_) {}
    entry.source = null;
  }

  const offset = fromStart ? 0 : Math.max(0, Math.min(buf.duration, entry.pauseOffset));
  const src = ctx.createBufferSource();
  src.buffer = buf;
  src.loop = Boolean(loop || entry.loop);
  src.playbackRate.value = entry.rate;

  const gain = ctx.createGain();
  gain.gain.value = entry.volume;

  let tail = gain;
  if (typeof ctx.createStereoPanner === "function") {
    const panner = ctx.createStereoPanner();
    panner.pan.value = entry.pan;
    gain.connect(panner);
    panner.connect(getGroupGain(entry.group));
    entry.panner = panner;
  } else {
    gain.connect(getGroupGain(entry.group));
    entry.panner = null;
  }
  src.connect(tail);

  src.onended = () => {
    if (entry.source === src && !src.loop) {
      entry.playing = false;
      entry.paused = false;
      entry.pauseOffset = 0;
      entry.source = null;
    }
  };

  entry.source = src;
  entry.gain = gain;
  entry.loop = src.loop;
  entry.startedAt = ctx.currentTime - (offset / Math.max(0.0001, entry.rate));
  entry.pauseOffset = offset;
  entry.playing = true;
  entry.paused = false;

  src.start(0, offset);
  return true;
}

export function waStop(id) {
  const entry = state.sources.get(id);
  if (!entry) return;
  if (entry.source) {
    try { entry.source.stop(); } catch (_) {}
    try { entry.source.disconnect(); } catch (_) {}
    entry.source = null;
  }
  entry.playing = false;
  entry.paused = false;
  entry.pauseOffset = 0;
}

export function waPause(id) {
  const ctx = state.ctx;
  const entry = state.sources.get(id);
  if (!ctx || !entry || !entry.playing) return;
  entry.pauseOffset = (ctx.currentTime - entry.startedAt) * entry.rate;
  if (entry.source) {
    try { entry.source.stop(); } catch (_) {}
    try { entry.source.disconnect(); } catch (_) {}
    entry.source = null;
  }
  entry.playing = false;
  entry.paused = true;
}

export function waSetVolume(id, vol) {
  const entry = state.sources.get(id);
  if (!entry) return;
  entry.volume = Math.max(0, Math.min(2, vol));
  if (entry.gain) {
    entry.gain.gain.value = entry.volume;
  }
}

export function waSetPan(id, pan) {
  const entry = state.sources.get(id);
  if (!entry) return;
  entry.pan = Math.max(-1, Math.min(1, pan));
  if (entry.panner) {
    entry.panner.pan.value = entry.pan;
  }
}

export function waSetPlaybackRate(id, rate) {
  const ctx = state.ctx;
  const entry = state.sources.get(id);
  if (!entry) return;
  const clamped = Math.max(0.1, Math.min(4.0, rate));
  if (ctx && entry.playing) {
    const posSec = (ctx.currentTime - entry.startedAt) * entry.rate;
    entry.startedAt = ctx.currentTime - (posSec / clamped);
  }
  entry.rate = clamped;
  if (entry.source) {
    entry.source.playbackRate.value = clamped;
  }
}

export function waGetPositionMs(id) {
  const ctx = state.ctx;
  const buf = state.buffers.get(id);
  const entry = state.sources.get(id);
  if (!ctx || !buf || !entry) return 0;
  if (entry.playing) {
    let sec = (ctx.currentTime - entry.startedAt) * entry.rate;
    if (entry.loop && buf.duration > 0) sec = sec % buf.duration;
    return Math.max(0, sec * 1000.0);
  }
  return Math.max(0, entry.pauseOffset * 1000.0);
}

export function waIsPlaying(id) {
  const entry = state.sources.get(id);
  return entry ? Boolean(entry.playing) : false;
}

export function waDispose(id) {
  waStop(id);
  state.buffers.delete(id);
  state.sources.delete(id);
}

window.__otkWebAudio = {
  waInit,
  waGetState,
  waGetCurrentTimeMs,
  waSetMasterVolume,
  waSetGroupVolume,
  waDecodeAudio,
  waGetDurationMs,
  waPlay,
  waStop,
  waPause,
  waSetVolume,
  waSetPan,
  waSetPlaybackRate,
  waGetPositionMs,
  waIsPlaying,
  waDispose,
};
