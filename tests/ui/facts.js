// Fun facts: shown under the call in presenter mode, a different one each New game,
// starting over after the last; the setting hides them.
async function test(t) {
  await setup();
  const G = window.__dbg.G, name = Object.keys(G.facts || {})[0];
  t.ok('this set has facts', !!name);
  if (!name) return;
  await present();
  const seen = [];
  for (let round = 0; round <= G.facts[name].length; round++) {
    callNames([name]); await wait(20);
    seen.push(($('sNow').querySelector('.s-fact') || {}).textContent || '');
    $('reset').click(); $('reset').click(); await wait(20);
  }
  const n = G.facts[name].length;
  t.ok('each round shows a different fact', new Set(seen.slice(0, n)).size === n, seen.join(' | '));
  t.ok('facts start over after the last one', seen[n] === seen[0]);
  $('showFacts').checked = false; $('showFacts').onchange(); callNames([name]); await wait(20);
  t.ok('the setting hides facts', !$('sNow').querySelector('.s-fact'));
  $('showFacts').checked = true; $('showFacts').onchange();
}
