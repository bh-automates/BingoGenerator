// Called board with 8, 10, 12 and 15 pictures per letter: pictures stay at least 16px and the
// panel never scrolls; tapping a picture shows its name.
// sizes: 390x844 844x390 932x430 1180x820 1920x1080
async function test(t) {
  await setup();
  callFirst(14);
  await present(); $('sViewBoard').click();
  const G = window.__dbg.G, base = JSON.parse(JSON.stringify(G.columns));
  for (const k of [8, 10, 12, 15]) {
    G.letters.forEach(L => { const c = base[L]; G.columns[L] = Array.from({length: k}, (_, i) => c[i % c.length]); });
    $('stage').classList.remove('wide-board'); window.__dbg.rss(); await wait(80);
    const tile = document.querySelector('#sStatus .s-mb .t'), size = Math.round(tile.getBoundingClientRect().width);
    t.ok(k + ' per letter: pictures at least 16px', size >= 16, size + 'px');
    t.ok(k + ' per letter: no scrollbar', fits($('sStatus')));
  }
  document.querySelector('#sStatus .s-mb .t').click(); await wait(20);
  t.ok('tapping a picture shows its name', !$('sTip').hidden && $('sTip').textContent.length > 1, $('sTip').textContent);
}
