// Drives headless Chrome or Edge with no packages: open a page, press keys, take screenshots, read errors, measure frames.
//   node shoot.mjs steps.json        (Node 22 or later; set CHROME to a browser if none is found)
// steps: [{ "url", "settle"?: ms }, { "size": [w, h, dpr?], "mobile"?: true }, { "wait": ms }, { "eval": "js" }, { "shot": "a.png", "clip"?: [x, y, w, h, scale?] },
//         { "drag": [x1, y1, x2, y2] }, a click or drag may also be js that returns the numbers
//         { "key": "KeyD", "hold"?: ms }, { "move": [x, y] }, { "click": [x, y] }, { "fps": ms }]
// Page errors are printed; the exit code is 1 if there were any.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const exe = [process.env.CHROME, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((p) => p && existsSync(p));
if (!exe) throw new Error('No Chrome or Edge found: set CHROME to its path.');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), prof = mkdtempSync(join(tmpdir(), 'shoot-')), port = 9300 + Math.floor(Math.random() * 600);
const proc = spawn(exe, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--no-first-run', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
let tab, id = 0, bad = 0; const wait = new Map();
for (let i = 0; i < 80 && !tab; i++) { await sleep(200); try { tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page'); } catch {} }
if (!tab) { proc.kill(); throw new Error('The browser did not start.'); }
const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
ws.onmessage = ({ data }) => {
  const m = JSON.parse(data), p = m.params;
  if (m.id) { wait.get(m.id)?.(m); wait.delete(m.id); } else if (m.method === 'Runtime.exceptionThrown') { bad++; console.log('EXCEPTION', p.exceptionDetails.exception?.description ?? p.exceptionDetails.text); }
  else if (m.method === 'Runtime.consoleAPICalled') { if (p.type === 'error') bad++; console.log(p.type.toUpperCase(), p.args.map((a) => a.description ?? a.value).join(' ')); } else if (m.method === 'Log.entryAdded' && p.entry.level === 'error') { bad++; console.log('LOG', p.entry.text, p.entry.url ?? ''); }
};
const send = (method, params = {}) => new Promise((r) => { wait.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const run = async (js) => { const { result } = await send('Runtime.evaluate', { expression: js, awaitPromise: true, returnByValue: true }); if (result.exceptionDetails) { bad++; return 'ERROR ' + (result.exceptionDetails.exception?.description ?? result.exceptionDetails.text); } return result.result.value; };
try {
  for (const d of ['Runtime', 'Page', 'Log']) await send(d + '.enable');
  for (const s of JSON.parse(readFileSync(process.argv[2], 'utf8'))) {
    if (s.size) await send('Emulation.setDeviceMetricsOverride', { width: s.size[0], height: s.size[1], deviceScaleFactor: s.size[2] ?? 1, mobile: !!s.mobile });
    if (s.url) { await send('Page.navigate', { url: s.url }); await sleep(s.settle ?? 2000); }
    if (s.wait) await sleep(s.wait);
    if (s.move) await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: s.move[0], y: s.move[1] });
    if (typeof s.click === 'string') s.click = await run(s.click); if (typeof s.drag === 'string') s.drag = await run(s.drag);
    if (s.drag) { const [a, b, c, d] = s.drag, at = (type, x, y, x2 = {}) => send('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons: 1, clickCount: 1, ...x2 }); await at('mouseMoved', a, b, { buttons: 0, button: 'none' }); await at('mousePressed', a, b); for (let i = 1; i <= 12; i++) { await at('mouseMoved', a + (c - a) * i / 12, b + (d - b) * i / 12); await sleep(16); } await at('mouseReleased', c, d); }
    if (s.click) for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: s.click[0], y: s.click[1], button: 'left', clickCount: 1 });
    if (s.key) { await send('Input.dispatchKeyEvent', { type: 'keyDown', code: s.key, key: s.key }); await sleep(s.hold ?? 60); await send('Input.dispatchKeyEvent', { type: 'keyUp', code: s.key, key: s.key }); }
    if (s.eval) console.log(JSON.stringify(await run(s.eval)));
    if (s.fps) console.log(await run(`new Promise((done) => { const t = []; let a = performance.now(); const e = a + ${s.fps}; (function f(n) { t.push(n - a); a = n; n < e ? requestAnimationFrame(f) : (t.shift(), t.sort((x, y) => x - y), done('fps ' + (1000 * t.length / t.reduce((x, y) => x + y, 0)).toFixed(0) + ', slowest 1% ' + t[Math.floor(t.length * .99)].toFixed(0) + ' ms')); })(a); })`));
    if (s.shot) { const { result } = await send('Page.captureScreenshot', { format: 'png', ...(s.clip && { clip: { x: s.clip[0], y: s.clip[1], width: s.clip[2], height: s.clip[3], scale: s.clip[4] ?? 1 } }) }); writeFileSync(s.shot, Buffer.from(result.data, 'base64')); console.log('saved', s.shot); }
  }
} finally { send('Browser.close').catch(() => {}); await sleep(500); proc.kill(); await sleep(300); try { rmSync(prof, { recursive: true, force: true }); } catch {} }
process.exit(bad ? 1 : 0);
