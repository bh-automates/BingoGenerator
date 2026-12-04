// Checks sw.js (the offline worker) in Node with a fake network and cache: pages always come fresh
// from the network (no 10-minute GitHub Pages cache), and offline or a slow network falls back to the
// saved copy. Prints a JSON list of {name, ok, detail}. Run by tests/run_ui.py.
const fs = require('fs'), vm = require('vm'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'sw.js'), 'utf8').replace('const PAGE_WAIT = 4000;', 'const PAGE_WAIT = 60;');
const results = [], ok = (name, cond, detail) => results.push({name, ok: !!cond, detail: String(detail === undefined ? cond : detail)});
const ORIGIN = 'https://bh-automates.github.io';
function world(net) {
  const store = new Map(), handlers = {}, calls = [];
  const res = (body, extra) => Object.assign({body, ok: true, redirected: false, type: 'basic', clone() { return this; }}, extra);
  const ctx = {
    self: {addEventListener: (t, f) => { handlers[t] = f; }, skipWaiting: () => {}, clients: {claim: () => {}}},
    location: {origin: ORIGIN},
    caches: {
      match: r => Promise.resolve(store.get(typeof r === 'string' ? new URL(r, ORIGIN + '/BingoGenerator/').href : r.url)),
      open: () => Promise.resolve({put: (r, v) => { store.set(r.url, v); }, addAll: () => Promise.resolve()}),
      keys: () => Promise.resolve([]), delete: () => Promise.resolve(true)},
    fetch: (r, init) => { calls.push({url: typeof r === 'string' ? r : r.url, init}); return net(r, init, res); },
    URL, Promise, setTimeout, console,
  };
  vm.runInNewContext(src, ctx);
  const get = (url, mode = 'navigate') => {
    let p; handlers.fetch({request: {url: ORIGIN + url, method: 'GET', mode}, respondWith: x => { p = x; }});
    // a case that never answers is a failure, not a hang
    return Promise.race([p, new Promise(r => setTimeout(() => r({body: '(no answer after 1.5 s)'}), 1500))]);
  };
  return {store, calls, get, res};
}
(async () => {
  const PAGE = ORIGIN + '/BingoGenerator/index.html';
  // 1. Online with an old saved copy: the new page comes from the network, asked for with no-cache
  let w = world((r, init, res) => Promise.resolve(res('new')));
  w.store.set(PAGE, {body: 'old'});
  let out = await w.get('/BingoGenerator/index.html');
  ok('online: a refresh gets the newest page, not the saved one', out && out.body === 'new', out && out.body);
  ok('the page is asked for with cache: no-cache (skips the 10-minute GitHub Pages cache)', w.calls[0] && w.calls[0].init && w.calls[0].init.cache === 'no-cache', JSON.stringify(w.calls[0] && w.calls[0].init));
  await new Promise(r => setTimeout(r, 10));
  ok('the new page is saved for offline use', w.store.get(PAGE) && w.store.get(PAGE).body === 'new');
  // 2. Offline with a saved copy: the saved page
  w = world(() => Promise.reject(new TypeError('offline')));
  w.store.set(PAGE, {body: 'saved'});
  out = await w.get('/BingoGenerator/index.html');
  ok('offline: the saved page still opens', out && out.body === 'saved', out && out.body);
  // 3. Offline, a page never saved: the library caller instead
  w = world(() => Promise.reject(new TypeError('offline')));
  w.store.set(ORIGIN + '/BingoGenerator/index.html', {body: 'library'});
  out = await w.get('/BingoGenerator/library/x/caller.html');
  ok('offline, never-opened page: falls back to the library caller', out && out.body === 'library', out && out.body);
  // 4. A network that hangs: the saved page after the wait, not forever
  w = world(() => new Promise(() => {}));
  w.store.set(PAGE, {body: 'saved'});
  const t0 = Date.now(); out = await w.get('/BingoGenerator/index.html');
  ok('a stalled network falls back to the saved page after the wait', out && out.body === 'saved' && Date.now() - t0 < 1000, (out && out.body) + ' in ' + (Date.now() - t0) + ' ms');
  // 5. A redirect (no trailing slash): followed by the browser's own request
  w = world((r, init, res) => Promise.resolve(typeof r === 'string' ? res('redir', {redirected: true}) : res('final')));
  out = await w.get('/BingoGenerator');
  ok('a redirected page is fetched the browser\'s way', out && out.body === 'final', out && out.body);
  // 6. Pictures and icons: still cache first (a changed one gets a new cache name, so it's fetched again)
  w = world((r, init, res) => Promise.resolve(res('net')));
  w.store.set(ORIGIN + '/BingoGenerator/app/icon.svg', {body: 'cached'});
  out = await w.get('/BingoGenerator/app/icon.svg', 'no-cors');
  ok('icons still come from the saved copy first', out && out.body === 'cached', out && out.body);
  // 7. How It Works (tour.html): not in the install list (every guest phone installs the worker), but
  //    saved the first time it's opened, page and pictures, so it opens offline after that
  const core = (src.match(/const CORE = \[(.*?)\];/) || [])[1] || '';
  ok('guests don\'t download the tour on install', core && !core.includes('tour'), core);
  w = world((r, init, res) => Promise.resolve(res('net')));
  await w.get('/BingoGenerator/tour.html');
  await w.get('/BingoGenerator/tour/hero-tv.webp', 'no-cors');
  await new Promise(r => setTimeout(r, 10));
  ok('opening the tour saves the page and its pictures for offline', w.store.has(ORIGIN + '/BingoGenerator/tour.html') && w.store.has(ORIGIN + '/BingoGenerator/tour/hero-tv.webp'), [...w.store.keys()].join(' '));
  process.stdout.write(JSON.stringify(results));
})();
