// Player card layout: Card Options menu (Full Screen, second card, title on/off, Clear Marks), the card
// filling a sideways phone with no scrolling, two cards side by side sideways (tabs upright), and
// marked squares that stand out.
// query: ?play=christmas%2F2026-11-27-christ-centered-30-cards&win=line&card=7
// sizes: 390x844 390x664 844x390 568x300 1024x700
// budget: 9000
async function test(t) {
  await wait(400);
  const side = innerWidth > innerHeight, cards = () => [$('pCard'), $('pCard2')].filter(c => c.firstChild && visible(c));
  const noScroll = () => document.documentElement.scrollHeight <= innerHeight + 1 && document.documentElement.scrollWidth <= innerWidth + 1;
  const cell = (k, i) => document.querySelector((k ? '#pCard2' : '#pCard') + ' button[data-i="' + i + '"]');
  // stronger marks
  t.ok('the card button reads Card #7', /Card\s#7/.test($('pCardBtn').textContent), $('pCardBtn').textContent);
  cell(0, 0).click(); await wait(50);
  const m = getComputedStyle(cell(0, 0)), u = getComputedStyle(cell(0, 1));
  t.ok('a marked square has a strong tint and a coloured border', m.backgroundColor !== u.backgroundColor && /inset/.test(m.boxShadow) && (m.backgroundColor.match(/\d+/g) || []).slice(0, 3).some(v => +v < 200), m.backgroundColor + ' ' + m.boxShadow);
  // the top: card, win rule, Options; nothing else
  t.ok('the top holds the card, the win rule and Options only', visible($('pCardBtn')) && visible($('pWin')) && visible($('pMenuBtn')) && !visible($('pClear')) && overlaps(['pCardBtn', 'pWin', 'pMenuBtn']) === 0);
  if (side) {
    t.ok('sideways: the card fits the screen, no scrolling', noScroll() && inView($('pCard').firstChild), document.documentElement.scrollHeight + ' / ' + innerHeight);
    t.ok('sideways: the card fills most of the height', $('pCard').firstChild.getBoundingClientRect().height > innerHeight * 0.85, Math.round($('pCard').firstChild.getBoundingClientRect().height));
  }
  // Options
  $('pMenuBtn').click(); await wait(50);
  t.ok('Options opens the menu, on screen', visible($('pMenu')) && inView($('pMenu')) && $('pMenuBtn').getAttribute('aria-expanded') === 'true');
  t.ok('the menu has Full Screen, the title switch and Clear Marks', visible($('pFull')) === !!document.fullscreenEnabled && visible($('pHead').closest('label')) && visible($('pClear')));
  t.ok(side ? 'sideways: Add a Second Card is offered' : 'upright: no second card option', visible($('pAdd2')) === side);
  $('pHead').click(); await wait(50);
  t.ok('Card Title & Picture off hides the title and scene, and is remembered', !visible(document.querySelector('#pCard .pc-top')) && localStorage.getItem('bingo-player:head') === 'false');
  if (side) t.ok('sideways without the title: still no scrolling', noScroll());
  $('pHead').click(); await wait(50);
  $('pClear').click(); await wait(20);
  t.ok('Clear Marks waits for a second tap', document.querySelectorAll('#pCard .on').length === 1);
  $('pClear').click(); await wait(50);
  t.ok('then clears and closes the menu', document.querySelectorAll('#pCard .on').length === 0 && $('pMenu').hidden);
  $('pMenuBtn').click(); await wait(20);
  const c3 = cell(0, 3); c3.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); c3.click(); await wait(30);
  t.ok('a tap outside the menu closes it without marking the square', $('pMenu').hidden && document.querySelectorAll('#pCard .on').length === 0);
  cell(0, 3).click(); await wait(20);
  t.ok('and the next tap marks as usual', document.querySelectorAll('#pCard .on').length === 1);
  cell(0, 3).click(); await wait(500); cell(0, 3).click(); await wait(20);
  t.ok('two slow taps (over 450 ms apart) do not unmark', document.querySelectorAll('#pCard .on').length === 1);
  cell(0, 3).click(); await wait(20);
  t.ok('a quick second tap does', document.querySelectorAll('#pCard .on').length === 0);
  $('pMenuBtn').click(); await wait(20);
  document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}));
  t.ok('Esc closes the menu', $('pMenu').hidden);
  // a second card (offered sideways; a saved second card shows upright as tabs)
  if (side) { $('pMenuBtn').click(); await wait(20); $('pAdd2').click(); await wait(50); }
  else window.__dbg.pick2 ? window.__dbg.pick2(12) : null;
  if (side) {
    t.ok('the picker asks for a second card, and card #7 is taken', !$('pPick').hidden && /Second/.test($('pPickT').textContent) && document.querySelector('#pNums button[data-no="7"]').disabled);
    document.querySelector('#pNums button[data-no="12"]').click(); await wait(80);
    t.ok('two cards side by side, both whole, no scrolling', cards().length === 2 && cards().every(inView) && overlaps(['pCard', 'pCard2']) === 0 && noScroll());
    const a = $('pCard').getBoundingClientRect(), b = $('pCard2').getBoundingClientRect();
    t.ok('same size, same top', Math.abs(a.width - b.width) < 1 && Math.abs(a.top - b.top) < 1);
    t.ok('both card buttons show', visible($('pCardBtn')) && visible($('pCardBtn2')) && /12/.test($('pCardBtn2').textContent));
    for (const i of [0, 1, 2, 3, 4]) cell(1, i).click(); await wait(50);
    t.ok('BINGO names the card that won', !$('pBingo').hidden && /Card #12/.test($('pBingo').textContent) && !/#7/.test($('pBingo').textContent.split('Show')[0]) && inView($('pBingo')), $('pBingo').textContent);
    const sideEl = document.querySelector('.p-side');
    t.ok('the strip on the left fits without scrolling', sideEl.scrollHeight <= sideEl.clientHeight + 1, sideEl.scrollHeight + ' / ' + sideEl.clientHeight);
    t.ok('each card keeps its own marks', document.querySelectorAll('#pCard .on').length === 0 && document.querySelectorAll('#pCard2 .on').length === 5);
    t.ok('the second card is remembered', localStorage.getItem('bingo-player:card2:' + window.__dbg.G.id) === '12');
  } else {
    await wait(50);
    t.ok('upright two cards: tabs, one card at a time', cards().length === 1 && cards()[0] === $('pCard2') && visible($('pCardBtn2')) && $('pCardBtn2').classList.contains('cur'));
    $('pCardBtn').click(); await wait(50);
    t.ok('tapping the other tab shows that card', cards().length === 1 && cards()[0] === $('pCard') && $('pCardBtn').classList.contains('cur') && $('pPick').hidden);
    $('pCardBtn').click(); await wait(50);
    t.ok('tapping the shown tab opens the picker for it', !$('pPick').hidden && /Your Card/.test($('pPickT').textContent));
    $('pPickX').click(); await wait(30);
    t.ok('the tabs fit beside Options', overlaps(['pCardBtn', 'pCardBtn2', 'pWin', 'pMenuBtn']) === 0 && inView($('pMenuBtn')));
  }
}
