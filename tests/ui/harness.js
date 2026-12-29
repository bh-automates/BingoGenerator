// Shared helpers for tests/ui/*.js (added to the page by tests/run_ui.py).
// A test is `async function test(t)`; call t.ok(name, condition, detail) for each check.
const $ = id => document.getElementById(id);
const wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (cond, ms = 2000) => { for (let t = 0; t < ms && !cond(); t += 20) await wait(20); return !!cond(); };   // wait for something async (a file read)
const key = (k, target = document) => target.dispatchEvent(new KeyboardEvent('keydown', {key: k, bubbles: true, cancelable: true}));
const boardNames = () => { const G = window.__dbg.G; return G.letters.flatMap(L => G.columns[L]); };   // master board order
const callFirst = n => boardNames().slice(0, n).forEach(x => window.__dbg.toggle(x));  // mark (by hand) the first n pictures
const callNames = names => names.forEach(n => window.__dbg.toggle(n));                // mark these pictures by hand
const count = () => window.__dbg.called.length;                                       // how many have been called
const visible = el => { const b = el.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
const inView = el => { const b = el.getBoundingClientRect(); return b.left >= -1 && b.top >= -1 && b.right <= innerWidth + 1 && b.bottom <= innerHeight + 1; };
const overlaps = ids => {
  const els = ids.map($).filter(e => e && visible(e)); let n = 0;
  for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) {
    const a = els[i].getBoundingClientRect(), b = els[j].getBoundingClientRect();
    if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) n++;
  }
  return n;
};
const fits = el => el.scrollHeight <= el.clientHeight + 1;                    // no scrollbar needed
async function present() { $('info').hidden = true; await wait(150); }   // the caller screen is always open now
async function setup() { await wait(300); $('info').hidden = true; try { speechSynthesis.cancel(); } catch (e) {} $('speak').checked = false; }

async function runTest(fn) {
  const results = [];
  const t = {ok: (name, cond, detail) => results.push({name, ok: !!cond, detail: detail === undefined ? String(cond) : String(detail)})};
  try { await fn(t); } catch (e) { results.push({name: 'test ran without errors', ok: false, detail: e.message + ' ' + (e.stack || '').split('\n')[1]}); }
  // Script errors anywhere on the page, recorded by tests/run_ui.py's ERROR_CATCHER. A test that
  // expects one (damaged data, a missing feature) clears window.__pageErrors after checking it.
  const errs = window.__pageErrors || [];
  results.push({name: 'the page ran without script errors', ok: !errs.length, detail: errs.slice(0, 3).join(' | ') || 'none'});
  // Nothing outside the page was asked for: the test copy carries the repo's fonts (tests/run_ui.py),
  // and the app has no other outside service.
  const outside = [...new Set(performance.getEntriesByType('resource').map(e => e.name).filter(n => /^https?:/.test(n)).map(n => new URL(n).host))];
  results.push({name: 'the page asked no outside service for anything', ok: !outside.length, detail: outside.join(', ') || 'none'});
  document.body.setAttribute('data-test-result', JSON.stringify(results));
}
