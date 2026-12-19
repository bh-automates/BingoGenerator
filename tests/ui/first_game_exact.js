// A copied game link names the exact set (here Standard Bingo Classic 35), so a co-host's screen
// matches the printed cards.
// before: localStorage.clear(); (() => { const RD = Date, T = new RD(2026, 1, 10, 12).getTime(); window.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; })();
// query: ?theme=standard-bingo/2026-11-29-classic-7-per-letter-30-cards
// sizes: 1300x757
async function test(t) {
  await wait(300);
  t.ok('the exact set opens', __dbg.G.id === 'standard-bingo/2026-11-29-classic-7-per-letter-30-cards', __dbg.G.id);
  t.ok('a chosen link is remembered', JSON.parse(localStorage.getItem('bingo-caller:last')) === __dbg.G.id);
}
