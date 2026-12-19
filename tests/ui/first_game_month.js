// A first-time visitor gets this month's featured game (library/featured.json): July -> Standard Bingo
// Fireworks (its biggest set). Game Setup doesn't open by itself; the start screen names the game.
// Just opening the page doesn't pin that game to the device; a call (or a choice) does.
// before: localStorage.clear(); (() => { const RD = Date, T = new RD(2026, 6, 15, 12).getTime(); window.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; })();
// sizes: 390x844 1600x900
async function test(t) {
  await wait(300);
  t.ok('July opens Standard Bingo Fireworks, the biggest set', /standard-bingo\/.*fireworks-15/.test(__dbg.G.id), __dbg.G.id);
  t.ok('Game Setup stays closed so the game shows', $('info').hidden);
  t.ok('the start screen names it', /Fireworks · 75 pictures/.test(document.querySelector('.s-setup .sname small').textContent), document.querySelector('.s-setup .sname small').textContent);
  t.ok('Copy Link to This Game names this exact set', /\?theme=standard-bingo\/2026-11-29-fireworks-15-per-letter-30-cards$/.test(__dbg.gameLink()), __dbg.gameLink());
  t.ok('just opening the page doesn\'t pin this month\'s game to the device', localStorage.getItem('bingo-caller:last') === null);
  key(' '); await wait(300);
  t.ok('once a picture is called, the game is remembered', JSON.parse(localStorage.getItem('bingo-caller:last')) === __dbg.G.id);
}
