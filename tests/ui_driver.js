// Runs browser tests for tests/run_ui.py in ONE headless Chrome, over the DevTools protocol.
// Usage: node tests/ui_driver.js <chrome> <jobs.json> <parallel>
// jobs.json: [{id, url, w, h, budget, shot}]; prints [{id, out}] where out is the page's
// data-test-result (or null if the test never finished).
// Each job gets its own browser context (fresh storage, like a fresh profile), a page of exactly
// w x h CSS px (no browser chrome to subtract), and Chrome's virtual clock with `budget` ms, so
// waits in tests take no real time (as --virtual-time-budget did).
const {spawn} = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const [chrome, jobsFile, parallel = '4'] = process.argv.slice(2);
if (typeof WebSocket === 'undefined') { console.error(`Node ${process.version} has no built-in WebSocket: the browser tests need Node 22 or newer.`); process.exit(2); }
const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8'));
const sleep = ms => new Promise(r => setTimeout(r, ms));

function connect(url) {
  const ws = new WebSocket(url);
  let id = 0; const wait = new Map(), on = new Map();
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(new Error(d.error.message)) : ok(d.result); }
    else if (d.method) { const k = (d.sessionId || '') + ' ' + d.method; (on.get(k) || []).forEach(f => f(d.params)); on.delete(k); }
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => {
    const i = ++id; wait.set(i, [ok, no]); ws.send(JSON.stringify({id: i, method, params, sessionId})); });
  const once = (sessionId, method) => new Promise(r => { const k = sessionId + ' ' + method; on.set(k, (on.get(k) || []).concat(r)); });
  return new Promise((ok, no) => { ws.onopen = () => ok({send, once, close: () => ws.close()}); ws.onerror = no; });
}

async function run(c, job) {
  const {browserContextId} = await c.send('Target.createBrowserContext');
  try {
    const {targetId} = await c.send('Target.createTarget', {url: 'about:blank', browserContextId});
    const {sessionId: s} = await c.send('Target.attachToTarget', {targetId, flatten: true});
    await c.send('Page.enable', {}, s);
    await c.send('Emulation.setFocusEmulationEnabled', {enabled: true}, s);   // every page acts as the focused one
    await c.send('Emulation.setDeviceMetricsOverride', {width: job.w, height: job.h, deviceScaleFactor: 1, mobile: false}, s);
    await c.send('Emulation.setVirtualTimePolicy', {policy: 'pause'}, s);
    await c.send('Page.navigate', {url: job.url}, s);
    const done = c.once(s, 'Emulation.virtualTimeBudgetExpired');
    await c.send('Emulation.setVirtualTimePolicy', {policy: 'pauseIfNetworkFetchesPending', budget: job.budget}, s);
    await Promise.race([done, new Promise(r => setTimeout(r, 120000).unref())]);   // unref: never keep Node alive
    await c.send('Emulation.setVirtualTimePolicy', {policy: 'advance'}, s);
    const r = await c.send('Runtime.evaluate', {expression: "document.body && document.body.getAttribute('data-test-result')", returnByValue: true}, s);
    if (job.shot) {
      await sleep(800);   // real time: let pop-in animations and transitions finish before the picture
      const {data} = await c.send('Page.captureScreenshot', {format: 'png'}, s);
      fs.writeFileSync(job.shot, Buffer.from(data, 'base64'));
    }
    return r.result.value || null;
  } finally {
    await c.send('Target.disposeBrowserContext', {browserContextId}).catch(() => {});
  }
}

(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'bingo-ui-'));
  const proc = spawn(chrome, ['--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--mute-audio',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows',
    '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], {stdio: 'ignore'});
  const out = [];
  try {
    let port;
    for (let i = 0; i < 150 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch (e) {} }
    if (!port) throw new Error('Chrome did not start');
    const ver = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
    const c = await connect(ver.webSocketDebuggerUrl);
    const queue = jobs.slice();
    await Promise.all(Array.from({length: Math.max(1, +parallel)}, async () => {
      while (queue.length) { const job = queue.shift(); let res = null;
        try { res = await run(c, job); } catch (e) { res = JSON.stringify([{name: 'page finished the test', ok: false, detail: 'driver: ' + e.message}]); }
        out.push({id: job.id, out: res}); }
    }));
    c.close();
  } finally { proc.kill(); await sleep(300); fs.rmSync(prof, {recursive: true, force: true}); }
  process.stdout.write(JSON.stringify(out), () => process.exit(0));
})().catch(e => { console.error(e.message); process.exit(1); });
