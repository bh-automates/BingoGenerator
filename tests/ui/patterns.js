// Win patterns X, Plus and Picture Frame on card 1: one square short is no bingo, the full
// shape is. Uses the real game data, so it works whatever the set's pictures are.
async function test(t) {
  await setup();
  const G = window.__dbg.G, card = G.cards[0];
  const shapes = {winX: [0, 6, 12, 18, 24, 4, 8, 16, 20], winPlus: [10, 11, 12, 13, 14, 2, 7, 17, 22],
                  winFrame: [...Array(25).keys()].filter(i => i < 5 || i >= 20 || i % 5 === 0 || i % 5 === 4)};
  const ids = ['winLine', 'winCorners', 'winX', 'winPlus', 'winFrame', 'winAll'];
  for (const [id, cells] of Object.entries(shapes)) {
    $('reset').click(); $('reset').click(); await wait(20);
    ids.forEach(k => { $(k).checked = k === id; }); $('winLine').onchange();
    const names = cells.map(i => card[i]).filter(Boolean);
    callNames(names.slice(0, -1));
    $('cardno').value = '1'; $('check').click();
    t.ok(id + ': one short is not a bingo', /^No bingo/.test($('verdict').textContent), $('verdict').textContent);
    callNames(names.slice(-1));
    $('cardno').value = '1'; $('check').click();
    t.ok(id + ': full shape is a bingo', /^BINGO/.test($('verdict').textContent), $('verdict').textContent);
  }
  t.ok('every pattern has a little picture', document.querySelectorAll('#winsBox .pat').length === ids.length);
}
