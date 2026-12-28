// Player card: matches the printed card's pictures, marks and un-marks, shows BINGO under the
// link's patterns, saves marks, and caller shortcuts are off.
// query: ?play=christmas%2F2026-11-27-christ-centered-30-cards&win=line,x&card=7
// before: [['head', '"no"'], ['card:christmas/2026-11-27-christ-centered-30-cards', '{"a":1}'], ['card2:christmas/2026-11-27-christ-centered-30-cards', '"7"']].forEach(([k, v]) => localStorage.setItem('bingo-player:' + k, v));
// sizes: 390x701
async function test(t) {
  await wait(400);
  const G = window.__dbg.G;
  t.ok('player view shows, caller is hidden', !$('player').hidden && $('stage').hidden);
  t.ok('card number from the link', /^Card\s#7\b/.test($('pCardBtn').textContent));   // a no-break space keeps "Card #7" together
  // the `before:` line above saved the wrong kind of value for the header switch and both card numbers
  t.ok('damaged saved player settings fall back to their defaults', $('pHead').checked && document.querySelectorAll('#pCard .pc-cell').length === 25, $('pHead').checked);
  const labels = [...document.querySelectorAll('#pCard .pc-cell')].map(c => c.getAttribute('aria-label') || 'FREE');
  const expected = G.cards[6].map((n, i) => n === null ? 'FREE' : G.letters[i % 5] + ' ' + n);
  t.ok('same pictures in the same squares as printed card #7', JSON.stringify(labels) === JSON.stringify(expected));
  t.ok('win rules from the link', /a line or an X/.test($('pWin').textContent), $('pWin').textContent);
  for (const i of [0, 1, 2, 3, 4]) document.querySelector('#pCard button[data-i="' + i + '"]').click();
  t.ok('a full row shows BINGO', !$('pBingo').hidden && /a line/.test($('pBingo').textContent), $('pBingo').textContent);
  t.ok('winning squares light up', document.querySelectorAll('#pCard .win').length === 5);
  const sv = JSON.parse(localStorage.getItem('bingo-player:' + G.id + ':7'));
  t.ok('marks are saved, with the time', JSON.stringify(sv.marks) === '[0,1,2,3,4]' && Math.abs(sv.at - Date.now()) < 60000, JSON.stringify(sv));
  document.querySelector('#pCard button[data-i="1"]').click();
  t.ok('one tap on a marked square keeps it marked (and points to the note)', !$('pBingo').hidden && $('pNote').classList.contains('nudge'));
  document.querySelector('#pCard button[data-i="1"]').click();
  t.ok('a double tap unmarks it, which removes BINGO', $('pBingo').hidden);
  t.ok('the note says to double tap', /Double tap again to unmark it/.test($('pNote').textContent), $('pNote').textContent);
  key(' ');
  t.ok('caller shortcuts do nothing on a player card', localStorage.getItem('bingo-caller:' + G.id) === null);
  // marks from an earlier game (no change for 6 hours, or saved before marks carried a time) clear
  const k = 'bingo-player:' + G.id + ':', H = 3600 * 1000;
  localStorage.setItem(k + 3, JSON.stringify({marks: [0, 1], at: Date.now() - 5 * H}));
  window.__dbg.pick(3);
  t.ok('recent marks are kept', document.querySelectorAll('#pCard .pc-cell.on').length === 2);
  localStorage.setItem(k + 4, JSON.stringify({marks: [0, 1, 2], at: Date.now() - 7 * H}));
  window.__dbg.pick(4);
  t.ok('marks 7 hours old are cleared', document.querySelectorAll('#pCard .pc-cell.on').length === 0);
  localStorage.setItem(k + 5, '[0,1,2]');
  window.__dbg.pick(5);
  t.ok('marks saved with no time are cleared', document.querySelectorAll('#pCard .pc-cell.on').length === 0);
  for (const bad of ['null', '"x"', '7', '{"marks":5,"at":' + Date.now() + '}', '{oops']) {   // damaged marks never stop the card
    localStorage.setItem(k + 6, bad);
    let err = '';
    try { window.__dbg.pick(6); } catch (e) { err = e.message; }
    t.ok('damaged saved marks (' + bad.slice(0, 12) + ') open a clean card', !err && document.querySelectorAll('#pCard .pc-cell.on').length === 0, err);
  }
  document.querySelector('#pCard button[data-i="0"]').click();
  const now = Date.now; Date.now = () => now() + 7 * H;
  document.dispatchEvent(new Event('visibilitychange')); await wait(50);
  Date.now = now;
  t.ok('coming back to the card 7 hours later clears it', document.querySelectorAll('#pCard .pc-cell.on').length === 0);
}
