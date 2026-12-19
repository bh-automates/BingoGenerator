// Someone who played before keeps their last set, whatever the month.
// before: localStorage.clear(); (() => { const RD = Date, T = new RD(2026, 11, 10, 12).getTime(); window.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; })(); localStorage.setItem('bingo-caller:last', JSON.stringify('bridal-shower/2026-12-05-bridal-shower-30-cards'));
// sizes: 1300x757
async function test(t) {
  await wait(300);
  t.ok('a returning visitor keeps Bridal Shower in December', __dbg.G.id === 'bridal-shower/2026-12-05-bridal-shower-30-cards', __dbg.G.id);
}
