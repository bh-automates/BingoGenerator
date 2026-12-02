// Screenshots of the caller app in fixed states, for tests/snapshot.py (before/after comparisons).
// Usage: node tests/snapshot_screens.js <chrome> <outdir> <page.html> [<page.html> ...]
// Talks to headless Chrome over the DevTools protocol, so each size is the exact page size (no
// browser-chrome offset). Random calls and Math.random are seeded and animations are skipped, so
// two runs of the same code give identical pictures.
const {spawn} = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const [chrome, out, ...pages] = process.argv.slice(2);
if (typeof WebSocket === 'undefined') { console.error(`Node ${process.version} has no built-in WebSocket: this needs Node 22 or newer.`); process.exit(2); }
const SIZES = [[390, 844], [844, 390], [1600, 900]];
const SEED = `(() => { let s = 20261201; const r = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  Math.random = r; crypto.getRandomValues = a => { for (let i = 0; i < a.length; i++) a[i] = Math.floor(r() * 4294967296); return a; };
  document.addEventListener('DOMContentLoaded', () => { const st = document.createElement('style');
    st.textContent = '*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important;caret-color:transparent!important}';
    document.head.appendChild(st); });
  // The app version (Game Setup's Source line) is a hash of the app's code, so it changes with any code change by design.
  new MutationObserver(() => { const v = document.getElementById('appVer'); if (v && v.textContent !== '0000000') v.textContent = '0000000'; })
    .observe(document, {childList: true, subtree: true}); })();`;
// Each step: [name, code run in the page before the picture]
const KEY = k => `document.dispatchEvent(new KeyboardEvent('keydown', {key: '${k}', bubbles: true, cancelable: true}));`;
const CALLER = [
  ['first-run', ''],
  ['start', `document.getElementById('info').hidden = true;`],
  ['master', `for (let i = 0; i < 9; i++) document.getElementById('sNext').click(); ${KEY('1')}`],
  ['called', KEY('2')], ['cards', KEY('3')], ['winners', KEY('4')],
  ['card-map', `${KEY('3')} await wait(100); document.querySelector('#sStatus [data-no="3"]').click();`],
  ['panel-hidden', `${KEY('Escape')} ${KEY('5')}`],
  ['controls', `${KEY('5')} ${KEY('1')} ${KEY('w')}`],
  ['help', `${KEY('w')} ${KEY('?')}`],
  ['setup', `${KEY('Escape')} ${KEY('e')}`],
  ['dark-master', `${KEY('e')} ${KEY('d')} ${KEY('1')}`],
  ['dark-controls', KEY('w')],
  ['dark-setup', `${KEY('w')} ${KEY('e')}`],
  ['dark-called', `${KEY('e')} ${KEY('2')}`],
];
const PLAYER = [['player', ''], ['player-marked', `for (const i of [0, 1, 2, 3, 4]) document.querySelector('#pCard button[data-i="' + i + '"]').click();`]];

function cdp(ws) {
  let id = 0; const wait = new Map(), events = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(new Error(JSON.stringify(d.error))) : ok(d.result); } else events.push(d); };
  return (method, params = {}, sessionId) => new Promise((ok, no) => { const i = ++id; wait.set(i, [ok, no]); ws.send(JSON.stringify({id: i, method, params, sessionId})); });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function shoot(send, url, steps, w, h, prefix) {
  const {browserContextId} = await send('Target.createBrowserContext');      // fresh storage per run
  const {targetId} = await send('Target.createTarget', {url: 'about:blank', browserContextId});
  const {sessionId: s} = await send('Target.attachToTarget', {targetId, flatten: true});
  await send('Page.enable', {}, s);
  await send('Emulation.setDeviceMetricsOverride', {width: w, height: h, deviceScaleFactor: 1, mobile: false}, s);
  await send('Page.addScriptToEvaluateOnNewDocument', {source: SEED}, s);
  await send('Page.navigate', {url}, s);
  await sleep(1500);
  for (const [name, code] of steps) {
    const r = await send('Runtime.evaluate', {expression: `(async () => { const wait = ms => new Promise(r => setTimeout(r, ms)); ${code} await wait(250);
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); })()`, awaitPromise: true}, s);
    if (r.exceptionDetails) throw new Error(prefix + ' ' + name + ': ' + (r.exceptionDetails.exception || {}).description);
    const {data} = await send('Page.captureScreenshot', {format: 'png'}, s);
    fs.writeFileSync(path.join(out, `${prefix}-${w}x${h}-${name}.png`), Buffer.from(data, 'base64'));
  }
  await send('Target.disposeBrowserContext', {browserContextId});
}

(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'bingo-snap-'));
  const proc = spawn(chrome, ['--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--mute-audio',
    '--num-raster-threads=1', '--disable-partial-raster', '--disable-gpu-rasterization', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], {stdio: 'ignore'});
  try {
    let port;
    for (let i = 0; i < 100 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch (e) {} }
    const ver = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
    const ws = new WebSocket(ver.webSocketDebuggerUrl);
    await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
    const send = cdp(ws);
    for (const page of pages) {
      const [file, query = ''] = page.split('?');
      const base = 'file://' + path.resolve(file), tag = path.basename(file) === 'index.html' ? 'index' : path.basename(path.dirname(path.resolve(file))) + '_' + path.basename(file, '.html');
      if (query) { await shoot(send, base + '?' + query, PLAYER, 390, 844, tag + '-play'); continue; }
      for (const [w, h] of SIZES) await shoot(send, base, CALLER, w, h, tag);
    }
    ws.close();
  } finally { proc.kill(); await sleep(300); fs.rmSync(prof, {recursive: true, force: true}); }
})().catch(e => { console.error(e.message); process.exit(1); });
