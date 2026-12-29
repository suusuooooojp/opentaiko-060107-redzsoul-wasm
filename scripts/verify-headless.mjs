#!/usr/bin/env node
// Zero-dependency headless Chrome verifier using Node 22's built-in WebSocket + CDP.
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const PORT = 8765;
const CDP_PORT = 9222;
const DIST_DIR = path.resolve(process.argv[2] || "dist/wwwroot");
const SCREENSHOT_PATH = path.resolve(process.argv[3] || "/tmp/opentaiko-verify.png");
const TIMEOUT_MS = Number(process.argv[4] || 45000);

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function waitForJson(url, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(url);
      if (res.ok) return await res.json();
    } catch (_) {}
    await sleep(250);
  }
  throw new Error(`Timed out waiting for ${url}`);
}

const server = spawn("python3", ["scripts/serve-dist.py", "--dir", DIST_DIR, "--port", String(PORT)], {
  stdio: ["ignore", "pipe", "pipe"],
});
server.stdout.on("data", (d) => process.stdout.write(String(d)));
server.stderr.on("data", (d) => process.stderr.write(String(d)));

const chromeArgs = [
  "--headless=new",
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--disable-gpu-sandbox",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
  "--ignore-gpu-blocklist",
  "--window-size=1280,720",
  `--remote-debugging-port=${CDP_PORT}`,
  `http://127.0.0.1:${PORT}/`,
];
const chrome = spawn("/usr/bin/google-chrome", chromeArgs, {
  stdio: ["ignore", "ignore", "pipe"],
});

let ws = null;
const consoleLogs = [];
const exceptions = [];
let nextId = 1;
const pending = new Map();

function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = nextId++;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
}

async function cleanup(exitCode = 0) {
  try { ws?.close(); } catch (_) {}
  try { chrome.kill("SIGTERM"); } catch (_) {}
  try { server.kill("SIGTERM"); } catch (_) {}
  process.exit(exitCode);
}

try {
  await sleep(800);
  const targets = await waitForJson(`http://127.0.0.1:${CDP_PORT}/json`, 15000);
  const page = targets.find((t) => t.type === "page") || targets[0];
  if (!page?.webSocketDebuggerUrl) throw new Error("No CDP page target found");

  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener("open", resolve, { once: true });
    ws.addEventListener("error", reject, { once: true });
  });

  ws.addEventListener("message", (ev) => {
    const msg = JSON.parse(String(ev.data));
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(JSON.stringify(msg.error)));
      else resolve(msg.result);
      return;
    }
    if (msg.method === "Runtime.consoleAPICalled") {
      const text = (msg.params.args || []).map((a) => a.value ?? a.description ?? JSON.stringify(a)).join(" ");
      consoleLogs.push(`[${msg.params.type}] ${text}`);
      if (msg.params.type === "error" || text.includes("OpenTaiko") || text.includes("StartGame") || text.includes("Frame error") || text.includes("Checks:") || text.includes("[Draw]")) {
        console.log(`[chrome:${msg.params.type}] ${text.slice(0, 500)}`);
      }
    } else if (msg.method === "Runtime.exceptionThrown") {
      const d = msg.params.exceptionDetails;
      const msgText = d.exception?.description || d.text || "unknown exception";
      exceptions.push(msgText);
      console.error(`[chrome:EXCEPTION] ${msgText.slice(0, 500)}`);
    }
  });

  await send("Runtime.enable");
  await send("Page.enable");

  const start = Date.now();
  let status = null;
  while (Date.now() - start < TIMEOUT_MS) {
    const res = await send("Runtime.evaluate", {
      expression: "JSON.stringify(window.__otkStatus || null)",
      returnByValue: true,
    });
    if (res?.result?.value) {
      status = JSON.parse(res.result.value);
      if (status && (status.phase === "running" || status.phase === "game_error" || status.phase === "error" || (status.phase === "ready" && status.assetsTotal === 0))) {
        break;
      }
    }
    await sleep(500);
  }

  // Send a test key event and let a few frames render
  const doNav = process.argv.includes("--nav");
  if (doNav) {
    const press = async (code, key) => {
      await send("Input.dispatchKeyEvent", { type: "keyDown", code, key });
      await sleep(120);
      await send("Input.dispatchKeyEvent", { type: "keyUp", code, key });
    };
    await sleep(3000);
    const s1 = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-1-title.png"), Buffer.from(s1.data, "base64"));

    await press("KeyF", "f");
    await sleep(4500);
    const s2 = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-2-entry.png"), Buffer.from(s2.data, "base64"));

    await press("ArrowLeft", "ArrowLeft");
    await sleep(400);
    await press("Enter", "Enter");
    await sleep(2200);
    const s3 = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-3-mode.png"), Buffer.from(s3.data, "base64"));

    if (process.argv.includes("--select") || process.argv.includes("--play") || process.argv.includes("--config")) {
      await press("Enter", "Enter");
      await sleep(3000);
      const s4 = await send("Page.captureScreenshot", { format: "png" });
      fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-4-songselect.png"), Buffer.from(s4.data, "base64"));

      if (process.argv.includes("--config")) {
        // [SHIFT]+[F1] from CStageSongSelect opens CStageConfig
        await send("Input.dispatchKeyEvent", { type: "keyDown", code: "ShiftLeft", key: "Shift", modifiers: 8 });
        await sleep(80);
        await send("Input.dispatchKeyEvent", { type: "keyDown", code: "F1", key: "F1", modifiers: 8 });
        await sleep(120);
        await send("Input.dispatchKeyEvent", { type: "keyUp", code: "F1", key: "F1", modifiers: 8 });
        await sleep(80);
        await send("Input.dispatchKeyEvent", { type: "keyUp", code: "ShiftLeft", key: "Shift" });
        await sleep(3000);
        const sc = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-5-config.png"), Buffer.from(sc.data, "base64"));
      } else if (process.argv.includes("--play")) {
        // Open folder "OpenTaiko Chapter V"
        await press("Enter", "Enter");
        await sleep(3500);
        // Move off "Close" bar onto "Katharsis (9C + Makotora Remix)"
        await press("KeyK", "k");
        await sleep(1500);
        const s5 = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-5-folder.png"), Buffer.from(s5.data, "base64"));

        // Select "Katharsis Remix" -> difficulty select
        await press("Enter", "Enter");
        await sleep(2000);
        const s6 = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-6-diff.png"), Buffer.from(s6.data, "base64"));

        // Move cursor: Back -> Options -> Easy (2x KeyK), then launch song!
        await press("KeyK", "k");
        await sleep(400);
        await press("KeyK", "k");
        await sleep(400);
        await press("Enter", "Enter");
        await sleep(8000);
        const s7 = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-7-game.png"), Buffer.from(s7.data, "base64"));

        if (process.argv.includes("--drum")) {
          // Hit Don (F/J) and Ka (D/K) alternating over ~10 seconds to test live drum input & judgement
          const drumSeq = [
            ["KeyF", "f"], ["KeyJ", "j"], ["KeyF", "f"], ["KeyD", "d"],
            ["KeyJ", "j"], ["KeyF", "f"], ["KeyK", "k"], ["KeyJ", "j"],
          ];
          for (let round = 0; round < 20; round++) {
            const [c, k] = drumSeq[round % drumSeq.length];
            await send("Input.dispatchKeyEvent", { type: "keyDown", code: c, key: k });
            await sleep(80);
            await send("Input.dispatchKeyEvent", { type: "keyUp", code: c, key: k });
            await sleep(220);
            if (round === 10) {
              const s8 = await send("Page.captureScreenshot", { format: "png" });
              fs.writeFileSync(SCREENSHOT_PATH.replace(/\.png$/, "-8-drum.png"), Buffer.from(s8.data, "base64"));
            }
          }
          await sleep(1000);
        }
      }
    }
  } else {
    await send("Input.dispatchKeyEvent", { type: "keyDown", code: "KeyF", key: "f" });
    await send("Input.dispatchKeyEvent", { type: "keyUp", code: "KeyF", key: "f" });
    await sleep(1500);
  }

  const finalRes = await send("Runtime.evaluate", {
    expression: "JSON.stringify({ status: window.__otkStatus || null, frames: window.__otkExports?.OpenTaikoWasm?.HostExports?.GetFrameCount?.() ?? -1, gameStatus: window.__otkExports?.OpenTaikoWasm?.HostExports?.GetGameStatus?.() ?? null })",
    returnByValue: true,
  });
  const finalState = finalRes?.result?.value ? JSON.parse(finalRes.result.value) : null;

  const shot = await send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(SCREENSHOT_PATH, Buffer.from(shot.data, "base64"));

  console.log("\n=== HEADLESS CHROME REPORT ===");
  console.log(JSON.stringify(finalState, null, 2));
  console.log(`Screenshot saved: ${SCREENSHOT_PATH} (${fs.statSync(SCREENSHOT_PATH).size} bytes)`);
  console.log(`Console entries: ${consoleLogs.length}, Uncaught exceptions: ${exceptions.length}`);

  fs.writeFileSync("/tmp/opentaiko-chrome-console.log", consoleLogs.join("\n"));
  await cleanup(0);
} catch (err) {
  console.error("[verify-headless] ERROR:", err);
  await cleanup(1);
}
