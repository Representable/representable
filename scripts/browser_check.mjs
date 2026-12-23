#!/usr/bin/env node
/*
 * Loads a page in headless Chromium, reports what went wrong, and optionally
 * runs steps in it and takes a screenshot. Needs Node 22+ and no packages.
 *
 *   node scripts/browser_check.mjs http://localhost:8000/faq \
 *     [--width=1400] [--height=1100] [--wait=8000] [--shot=page.png] \
 *     [--session=<sessionid cookie>] [--run=steps.js]
 *
 * steps.js is the body of an async function evaluated in the page. It has
 * sleep(ms) and click(selector), and whatever it returns is printed as JSON.
 * Exits with 1 if the page threw an error or a step failed.
 */
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { join } from "node:path";

const url = process.argv.slice(2).find((argument) => !argument.startsWith("--"));
const option = (name, fallback) =>
  process.argv.find((argument) => argument.startsWith(`--${name}=`))?.slice(name.length + 3) ?? fallback;
if (!url) {
  console.error("usage: node scripts/browser_check.mjs <url> [--width= --height= --wait= --shot= --session= --run=]");
  process.exit(2);
}

/** The newest headless shell Playwright has downloaded, unless CHROME says otherwise. */
function findChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const cache = join(homedir(), ".cache/ms-playwright");
  const builds = existsSync(cache)
    ? readdirSync(cache).filter((name) => name.startsWith("chromium_headless_shell-")).sort()
    : [];
  const binary = builds.length && join(cache, builds.at(-1), "chrome-headless-shell-linux64/chrome-headless-shell");
  if (binary && existsSync(binary)) return binary;
  console.error("No Chromium found. Run `npx playwright install chromium-headless-shell`, or set CHROME.");
  process.exit(2);
}

const profile = mkdtempSync(join(tmpdir(), "browser-check-"));
const chrome = spawn(findChrome(), [
  "--no-sandbox",
  // software WebGL, without which the maps stay blank
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
  "--remote-debugging-port=0",
  `--user-data-dir=${profile}`,
  `--window-size=${option("width", 1400)},${option("height", 1100)}`,
  "about:blank",
]);
const port = await new Promise((resolve, reject) => {
  chrome.stderr.on("data", (data) => {
    const match = String(data).match(/127\.0\.0\.1:(\d+)/);
    if (match) resolve(match[1]);
  });
  chrome.on("exit", () => reject(new Error("Chromium exited before it was ready")));
});

const sleep = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));
let failed = false;

try {
  const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  const socket = new WebSocket(targets.find((target) => target.type === "page").webSocketDebuggerUrl);
  await new Promise((resolve) => (socket.onopen = resolve));

  let lastId = 0;
  const waiting = new Map();
  const send = (method, params = {}) =>
    new Promise((resolve) => {
      waiting.set(++lastId, resolve);
      socket.send(JSON.stringify({ id: lastId, method, params }));
    });
  socket.onmessage = ({ data }) => {
    const { id, result, method, params } = JSON.parse(data);
    waiting.get(id)?.(result);
    if (method === "Runtime.exceptionThrown") {
      failed = true;
      const { exception, text, url: source, lineNumber } = params.exceptionDetails;
      console.log("page error:", exception?.description ?? text, source ? `(${source}:${lineNumber + 1})` : "");
    }
    if (method === "Runtime.consoleAPICalled" && params.type === "error") {
      console.log("console:", params.args.map((arg) => arg.value ?? arg.description).join(" "));
    }
    if (method === "Network.responseReceived" && params.response.status >= 400) {
      // queries can carry access tokens
      console.log("http", params.response.status, params.response.url.split("?")[0]);
    }
    // an alert() would otherwise block everything that follows
    if (method === "Page.javascriptDialogOpening") {
      console.log("dialog:", params.message);
      send("Page.handleJavaScriptDialog", { accept: true });
    }
  };

  await send("Runtime.enable");
  await send("Network.enable");
  await send("Page.enable");
  const session = option("session");
  if (session) await send("Network.setCookie", { name: "sessionid", value: session, url });
  await send("Page.navigate", { url });
  await sleep(Number(option("wait", 8000)));

  const steps = option("run");
  if (steps) {
    const evaluation = await send("Runtime.evaluate", {
      expression: `(async () => {
        const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
        const click = async (selector) => {
          const element = document.querySelector(selector);
          if (!element) throw new Error("nothing matches " + selector);
          element.click();
          await sleep(400);
        };
        ${readFileSync(steps, "utf8")}
      })()`,
      awaitPromise: true,
      returnByValue: true,
    });
    const { result, exceptionDetails } = evaluation ?? {};
    if (!evaluation) {
      failed = true;
      console.log("step failed: the page navigated away before the steps returned");
    } else if (exceptionDetails) {
      failed = true;
      console.log("step failed:", exceptionDetails.exception?.description ?? exceptionDetails.text);
    } else {
      console.log(JSON.stringify(result.value, null, 2));
    }
  }

  const screenshot = option("shot");
  if (screenshot) {
    const { data } = await send("Page.captureScreenshot");
    writeFileSync(screenshot, Buffer.from(data, "base64"));
  }
} finally {
  const exited = new Promise((resolve) => chrome.once("exit", resolve));
  chrome.kill();
  await exited;
  rmSync(profile, { recursive: true, force: true });
}
process.exit(failed ? 1 : 0);
