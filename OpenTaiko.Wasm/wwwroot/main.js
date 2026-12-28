import { dotnet } from "./_framework/dotnet.js";
import * as webaudio from "./webaudio-bridge.js";

const statusEl = document.getElementById("status");
const canvas = document.getElementById("canvas");

function setStatus(msg) {
  if (statusEl) statusEl.textContent = msg;
  console.log("[OpenTaiko-WASM]", msg);
}

window.__otkStatus = {
  phase: "booting",
  ready: false,
  errors: [],
  checks: {},
};

try {
  setStatus("Initializing Web Audio API bridge...");
  const waInfo = webaudio.waInit();
  window.__otkStatus.checks.webaudio = waInfo;

  setStatus("Starting .NET 10 browser-wasm runtime...");
  const { setModuleImports, getAssemblyExports, getConfig, runMain } = await dotnet
    .withDiagnosticTracing(false)
    .withConfig({
      environmentVariables: {
        DOTNET_CLI_TELEMETRY_OPTOUT: "1",
      },
    })
    .withModuleConfig({
      canvas,
      print: (txt) => console.log("[wasm]", txt),
      printErr: (txt) => {
        console.error("[wasm-err]", txt);
        window.__otkStatus.errors.push(String(txt));
      },
    })
    .create();

  setModuleImports("webaudio-bridge.js", {
    waGetState: () => webaudio.waGetState(),
    waGetCurrentTimeMs: () => webaudio.waGetCurrentTimeMs(),
    waSetMasterVolume: (vol) => webaudio.waSetMasterVolume(vol),
    waSetGroupVolume: (g, vol) => webaudio.waSetGroupVolume(g, vol),
    waDecodeAudio: (bytes, g) => webaudio.waDecodeAudio(bytes, g),
    waGetDurationMs: (id) => webaudio.waGetDurationMs(id),
    waPlay: (id, fromStart, loop) => webaudio.waPlay(id, fromStart, loop),
    waStop: (id) => webaudio.waStop(id),
    waPause: (id) => webaudio.waPause(id),
    waSetVolume: (id, vol) => webaudio.waSetVolume(id, vol),
    waSetPan: (id, pan) => webaudio.waSetPan(id, pan),
    waSetPlaybackRate: (id, rate) => webaudio.waSetPlaybackRate(id, rate),
    waGetPositionMs: (id) => webaudio.waGetPositionMs(id),
    waIsPlaying: (id) => webaudio.waIsPlaying(id),
    waDispose: (id) => webaudio.waDispose(id),
  });

  setModuleImports("host-bridge.js", {
    setHudStatus: (text) => setStatus(text),
    reportChecksJson: (json) => {
      try {
        const parsed = JSON.parse(json);
        window.__otkStatus.checks = { ...window.__otkStatus.checks, ...parsed };
        window.__otkStatus.ready = Boolean(parsed.allPassed);
        window.__otkStatus.phase = parsed.allPassed ? "ready" : "degraded";
        console.log("[OpenTaiko-WASM] Checks:", parsed);
      } catch (e) {
        console.error("Failed to parse checks JSON", e);
      }
    },
    getCanvasSize: () => `${canvas.width}x${canvas.height}`,
    fetchBinaryAsset: async (url) => {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
      return new Uint8Array(await res.arrayBuffer());
    },
  });

  const config = getConfig();
  const exports = await getAssemblyExports(config.mainAssemblyName);
  window.__otkExports = exports;

  // Wire keyboard input forwarding
  window.addEventListener("keydown", (e) => {
    if (exports?.OpenTaikoWasm?.HostExports?.OnKeyEvent) {
      exports.OpenTaikoWasm.HostExports.OnKeyEvent(e.code, true, e.repeat);
    }
  });
  window.addEventListener("keyup", (e) => {
    if (exports?.OpenTaikoWasm?.HostExports?.OnKeyEvent) {
      exports.OpenTaikoWasm.HostExports.OnKeyEvent(e.code, false, false);
    }
  });

  setStatus("Running OpenTaiko.Wasm Main...");
  await runMain(config.mainAssemblyName, []);

  // Start animation loop if exported
  if (exports?.OpenTaikoWasm?.HostExports?.TickFrame) {
    let last = performance.now();
    const loop = (now) => {
      const dt = Math.min(0.1, (now - last) / 1000.0);
      last = now;
      try {
        exports.OpenTaikoWasm.HostExports.TickFrame(now, dt);
      } catch (err) {
        console.error("[TickFrame]", err);
        window.__otkStatus.errors.push(String(err));
      }
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
} catch (err) {
  console.error("[OpenTaiko-WASM] Fatal boot error:", err);
  setStatus(`Boot error: ${err.message || err}`);
  window.__otkStatus.phase = "error";
  window.__otkStatus.errors.push(String(err));
}
