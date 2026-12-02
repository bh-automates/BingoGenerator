// Start headless Chrome with remote debugging, for tests/ui_driver.js and tests/snapshot_screens.js.
// A fresh CI machine can take a while to start Chrome the first time, so this waits up to a minute,
// says why if Chrome exits instead (its own error output), and tries once more with a fresh profile.
const {spawn} = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const BASE = ['--headless', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage', '--no-first-run',
  '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--remote-debugging-port=0'];

async function tryStart(chrome, flags, waitMs) {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'bingo-chrome-'));
  const proc = spawn(chrome, [...BASE, ...flags, `--user-data-dir=${prof}`, 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
  let err = '', exited = null;
  proc.stderr.on('data', d => { err = (err + d).slice(-2000); });
  proc.on('exit', code => { exited = code; });
  const stop = async () => { try { proc.kill(); } catch (e) {} await sleep(300); fs.rmSync(prof, {recursive: true, force: true}); };
  for (let t = 0; t < waitMs && exited === null; t += 100) {
    await sleep(100);
    try {
      const port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0];
      if (port) return {port, stop};
    } catch (e) {}
  }
  await stop();
  return {why: exited !== null ? `Chrome exited (code ${exited}): ${err.trim().slice(-600) || 'no output'}`
                               : `Chrome did not open its debugging port within ${waitMs / 1000} s`};
}

// -> {port, stop}; throws with the reason after two tries
async function startChrome(chrome, flags = [], waitMs = 60000) {
  const first = await tryStart(chrome, flags, waitMs);
  if (first.port) return first;
  const second = await tryStart(chrome, flags, waitMs);
  if (second.port) return second;
  throw new Error(`Chrome did not start (${chrome}). First try: ${first.why}. Second try: ${second.why}`);
}

module.exports = {startChrome};
