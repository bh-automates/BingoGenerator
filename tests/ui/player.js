// Player card: matches the printed card's pictures, marks and un-marks, shows BINGO under the
// link's patterns, saves marks, and caller shortcuts are off.
// query: ?play=christmas%2F2026-11-27-christ-centered-30-cards&win=line,x&card=7
// sizes: 390x844
async function test(t) {
  await wait(400);
  const G = window.__dbg.G;
  t.ok('player view shows, caller is hidden', !$('player').hidden && getComputedStyle(document.querySelector('main')).display === 'none');
  t.ok('card number from the link', $('pCardBtn').textContent.startsWith('Card #7'));
  const labels = [...document.querySelectorAll('#pCard .pc-cell')].map(c => c.getAttribute('aria-label') || 'FREE');
  const expected = G.cards[6].map((n, i) => n === null ? 'FREE' : G.letters[i % 5] + ' ' + n);
  t.ok('same pictures in the same squares as printed card #7', JSON.stringify(labels) === JSON.stringify(expected));
  t.ok('win rules from the link', /a line or an X/.test($('pWin').textContent), $('pWin').textContent);
  for (const i of [0, 1, 2, 3, 4]) document.querySelector('#pCard button[data-i="' + i + '"]').click();
  t.ok('a full row shows BINGO', !$('pBingo').hidden && /a line/.test($('pBingo').textContent), $('pBingo').textContent);
  t.ok('winning squares light up', document.querySelectorAll('#pCard .win').length === 5);
  t.ok('marks are saved', localStorage.getItem('bingo-player:' + G.id + ':7') === '[0,1,2,3,4]');
  document.querySelector('#pCard button[data-i="1"]').click();
  t.ok('un-marking removes BINGO', $('pBingo').hidden);
  key(' ');
  t.ok('caller shortcuts do nothing on a player card', localStorage.getItem('bingo-caller:' + G.id) === null);
}
