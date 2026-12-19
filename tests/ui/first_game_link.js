// A link with ?theme=christmas/classic opens that theme and style, even for someone who played another
// set before, and then leaves the address so a reload keeps what they pick next. Copy Link to This
// Game links the exact set (just the theme when it has one set).
// before: localStorage.clear(); (() => { const RD = Date, T = new RD(2026, 11, 10, 12).getTime(); window.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; })(); localStorage.setItem('bingo-caller:last', JSON.stringify('bridal-shower/2026-12-05-bridal-shower-30-cards'));
// query: ?theme=christmas/classic
// sizes: 390x844 1600x900
async function test(t) {
  await wait(300);
  t.ok('the link wins over the last-used set', /christmas\/.*classic-winter/.test(__dbg.G.id), __dbg.G.id);
  t.ok('?theme is taken off the address', !/[?&]theme=/.test(location.search), location.search);
  setInfo(true, true); await wait(100);
  $('gal').querySelector('[data-theme="bridal-shower"]').click(); await wait(250);
  t.ok('a one-set theme\'s link has no style', /\?theme=bridal-shower$/.test(__dbg.gameLink()), __dbg.gameLink());
  $('gameLink').click(); await wait(1600);
  t.ok('Copy Link to This Game says Copied', /Copied/.test($('gameLink').textContent));
}
