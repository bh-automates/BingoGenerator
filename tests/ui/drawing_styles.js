// Drawing styles: one theme drawn several ways (Standard Bingo: classic, ball, fireworks, seasons).
// Each saved set must show its own drawings, even though every style uses the same names ("7"),
// and fixed columns keep B 1-15, I 16-30 ... with smaller games using the lowest of each range.
// sizes: 390x844 844x390 1600x900
// budget: 12000
async function test(t) {
  await setup();
  const sel = $('themeSel');
  t.ok('Standard Bingo is in the theme list', [...sel.options].some(o => o.value === 'standard-bingo'));
  sel.value = 'standard-bingo'; sel.onchange(); await wait(50);
  const sets = [...$('setSel').options].map(o => o.value);
  const pick = word => sets.find(v => v.includes(word));
  const mark = {ball: 'r="46"', fireworks: 'sb-fireworks-7', seasons: 'sb-seasons-7'};
  const show = async id => { $('setSel').value = id; $('setSel').onchange(); await wait(50); };
  for (const style of ['ball', 'fireworks', 'seasons', 'classic-15']) {
    const id = pick(style);
    t.ok('there is a ' + style + ' set', !!id, sets.join(', '));
    if (!id) continue;
    await show(id);
    const icon = window.__dbg.T.icons['7'] || '';
    for (const [other, m] of Object.entries(mark)) {
      const want = style === other;
      t.ok(style + ' set ' + (want ? 'shows' : 'does not show') + ' ' + other + ' drawings', icon.includes(m) === want);
    }
  }
  // switching back must not keep another style's pictures (they share names)
  await show(pick('ball'));
  t.ok('switching back to ball shows ball drawings again', (window.__dbg.T.icons['7'] || '').includes(mark.ball));

  await show(pick('classic-7-'));
  const G = window.__dbg.G;
  t.ok('7 per letter uses the lowest of each column',
       G.columns.B.join() === '1,2,3,4,5,6,7' && G.columns.I[0] === '16' && G.columns.O.join() === '61,62,63,64,65,66,67',
       JSON.stringify(G.columns));

  // filled numbers clip with url(#id): every copy on the page must point at a clip shape that is
  // actually rendered (the page holds many copies; a hidden first copy doesn't clip)
  for (const style of ['fireworks', 'seasons']) {
    await show(pick(style));
    await present();
    for (let i = 0; i < 3; i++) { $('sNext').click(); await wait(300); }
    const users = [...document.querySelectorAll('#sNow [clip-path], #sRecent [clip-path]')];
    const bad = users.filter(el => {
      const id = (el.getAttribute('clip-path').match(/url\(#([^)]+)\)/) || [])[1];
      const cp = id && document.getElementById(id);
      return !cp || !el.closest('svg').contains(cp);
    });
    t.ok(style + ': called numbers clip with their own copy', users.length > 0 && bad.length === 0, users.length + ' clipped, ' + bad.length + ' borrowed');
    $('reset').click(); $('reset').click(); await wait(50);
  }

  // a few real calls with the ball set, for the screenshots: the call shows a number picture
  await show(pick('ball'));
  await present();
  for (let i = 0; i < 4; i++) { $('sNext').click(); await wait(400); }
  const now = $('sNow').innerHTML;
  t.ok('a call shows a ball picture', now.includes('r="46"'));
}
