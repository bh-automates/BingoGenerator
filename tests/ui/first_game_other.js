// A month with no featured game (February) uses "otherwise": Standard Bingo Classic, 75 pictures.
// before: localStorage.clear(); (() => { const RD = Date, T = new RD(2026, 1, 10, 12).getTime(); window.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; })();
// sizes: 1300x757
async function test(t) {
  await wait(300);
  t.ok('February opens Standard Bingo Classic 75', /standard-bingo\/.*classic-15/.test(__dbg.G.id), __dbg.G.id);
}
