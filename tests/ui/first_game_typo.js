// ?theme with a style that isn't there still opens that theme.
// before: localStorage.clear(); (() => { const RD = Date, T = new RD(2026, 1, 10, 12).getTime(); window.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; })();
// query: ?theme=christmas/typo
// sizes: 1300x757
async function test(t) {
  await wait(300);
  t.ok('a wrong style still opens Christmas', __dbg.G.theme === 'christmas', __dbg.G.id);
}
