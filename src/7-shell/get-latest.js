// Get Latest Version: drop the offline copy (service worker and its caches) and reload past the
// browser's own cache. Reset This Device (two taps) also clears everything this page saved here.
async function clearOffline() {   // never waits more than 2 s: some pages (a file on disk) never answer
  const work = (async () => {
    try { if (navigator.serviceWorker) for (const r of await navigator.serviceWorker.getRegistrations()) await r.unregister(); } catch (e) {}
    try { if (window.caches) for (const k of await caches.keys()) await caches.delete(k); } catch (e) {}
  })();
  await Promise.race([work, new Promise(r => setTimeout(r, 2000))]);
}
let goTo = url => location.replace(url);   // the test copy swaps this out (tests/run_ui.py)
function reloadFresh() { const u = new URL(location.href); u.searchParams.set('fresh', Date.now()); goTo(u.href); }
async function online() {   // can we reach the page right now? (a page opened from disk has nothing to check)
  if (!/^https?:$/.test(location.protocol)) return true;
  try {
    const u = new URL(location.href); u.searchParams.set('fresh', Date.now());
    const res = await Promise.race([fetch(u.href, {cache: 'no-store'}), new Promise((_, no) => setTimeout(no, 6000))]);
    return res.ok;
  } catch (e) { return false; }
}
async function getLatest(wipe) {
  if (!await online()) { flash('Offline: the saved copy stays until you’re connected'); return; }   // never drop the only copy
  await clearOffline();
  if (wipe) { try { Object.keys(localStorage).filter(k => /^bingo-(caller|player):/.test(k)).forEach(k => localStorage.removeItem(k)); } catch (e) {} }
  reloadFresh();
}
$('freshBtn').onclick = () => getLatest(false);
let wipeArmed = null;
$('wipeBtn').onclick = () => {
  const b = $('wipeBtn');
  if (!wipeArmed) { b.classList.add('armed'); wipeArmed = setTimeout(() => { wipeArmed = null; b.classList.remove('armed'); }, 3000); return; }
  clearTimeout(wipeArmed); wipeArmed = null; b.classList.remove('armed'); getLatest(true);
};
if (new URLSearchParams(location.search).has('fresh')) {   // tidy the address bar after a fresh reload
  const u = new URL(location.href); u.searchParams.delete('fresh'); try { history.replaceState(null, '', u.href); } catch (e) {}
}
