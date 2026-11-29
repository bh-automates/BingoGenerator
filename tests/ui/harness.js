// Shared helpers for tests/ui/*.js (added to the page by tests/run_ui.py).
// A test is `async function test(t)`; call t.ok(name, condition, detail) for each check.
const $ = id => document.getElementById(id);
const wait = ms => new Promise(r => setTimeout(r, ms));
const key = (k, target = document) => target.dispatchEvent(new KeyboardEvent('keydown', {key: k, bubbles: true, cancelable: true}));
const tiles = () => [...document.querySelectorAll('.tile')];                 // master board pictures, in board order
const callFirst = n => tiles().slice(0, n).forEach(x => x.click());           // mark the first n pictures as called
const callNames = names => names.forEach(n => tiles().find(x => x.querySelector('.n').textContent === n).click());
const count = () => parseInt($('count').textContent, 10);                     // "12 of 40 called" -> 12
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
  document.body.setAttribute('data-test-result', JSON.stringify(results));
}
