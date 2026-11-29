// sizes: 390x844 844x390 1600x900
// budget: 15000
// Presenter: start screen, the call's picture and letter badge, header pills, the bingo moment
// (pauses auto-call, Back to Calling resumes it), Dark Presenter, and Show on Presenter.
async function test(t) {
  await setup();
  await present();
  t.ok('start screen shows', !!$('sNow').querySelector('.s-start') && $('sNextL').textContent === 'Call First Picture', $('sNextL').textContent);
  t.ok('header has the count pill', /0 \/ \d+ called/.test($('sCountTop').textContent), $('sCountTop').textContent);
  t.ok('header pills fit beside the buttons', overlaps(['sCountTop', 'sCtl']) === 0 && overlaps(['sCountTop', 'sExit']) === 0);
  t.ok('scene band in the header', $('sTop').querySelectorAll('.scene').length === 1 || !window.__dbg.T.scenes.length);
  $('winX').click(); await wait(50);
  t.ok('start screen follows Win With', /X/.test($('sNow').textContent), $('sNow').textContent);
  $('winX').click(); await wait(50);
  $('chime').checked = false;
  $('sNext').click(); await wait(100);
  t.ok('call shows a halo and letter badge', !!$('sNow').querySelector('.s-halo svg') && !!$('sNow').querySelector('.s-call .lb'));
  t.ok('button reads Call Next', $('sNextL').textContent === 'Call Next');
  t.ok('Bingo Pop-Up is off by default', !$('sBingoPop').checked);
  $('sBingoPop').checked = true; $('sBingoPop').dispatchEvent(new Event('change'));
  // bingo moment: keep calling with the chime on until a card wins
  $('chime').checked = true; $('auto').checked = true; $('auto').dispatchEvent(new Event('change')); await wait(50);
  for (let i = 0; i < 60 && $('sCard').hidden; i++) { $('sNext').click(); await wait(10); }
  const open = !$('sCard').hidden && $('sCard').classList.contains('bingo');
  t.ok('bingo moment opens', open);
  if (open) {
    t.ok('bingo moment pauses auto-call', $('sPause').getAttribute('aria-pressed') === 'true');
    t.ok('bingo moment names the card', /Card #\d+/.test($('sCardT').textContent), $('sCardT').textContent);
    const n0 = count(); key('n'); key('z'); key('f'); await wait(50);
    t.ok('shortcuts wait during the bingo moment', count() === n0 && !$('stage').hidden && !$('sCard').hidden);
    const card = $('sCard').querySelector('.s-card-in');
    t.ok('BINGO! and × are in view', inView($('sCardX')) && card.scrollTop === 0);
    $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change'));
    t.ok('card dark and readable in Dark Presenter', getComputedStyle($('sCardT')).color === 'rgb(242, 241, 238)' && getComputedStyle(card).backgroundColor === 'rgb(27, 28, 33)', getComputedStyle($('sCardT')).color);
    $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
    key('Escape'); await wait(50);
    t.ok('Esc closes it, stays presenting and resumes', $('sCard').hidden && !$('stage').hidden && $('sPause').getAttribute('aria-pressed') === 'false');
  }
  $('auto').checked = false; $('auto').dispatchEvent(new Event('change'));
  // Bingo Pop-Up off: a small banner instead of the full-screen moment
  $('sBingoPop').checked = false; $('sBingoPop').dispatchEvent(new Event('change'));
  key('q'); await wait(30); key('q'); await wait(50);
  for (let i = 0; i < 60 && !$('toast').classList.contains('show'); i++) { $('sNext').click(); await wait(10); }
  t.ok('Bingo Pop-Up off shows the banner, not the pop-up', $('toast').classList.contains('show') && $('sCard').hidden);
  t.ok('Bingo Pop-Up choice is remembered', localStorage.getItem('bingo-caller:bingoPop') === 'false');
  $('sBingoPop').checked = true; $('sBingoPop').dispatchEvent(new Event('change'));
  // dark presenter, remembered
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change'));
  t.ok('dark presenter', $('stage').classList.contains('dark') && getComputedStyle($('stage')).backgroundColor === 'rgb(17, 18, 22)');
  t.ok('dark is remembered', localStorage.getItem('bingo-caller:stageDark') === 'true');
  key('?'); await wait(50);
  t.ok('help dark and readable in Dark Presenter', getComputedStyle($('help').querySelector('h3')).color === 'rgb(242, 241, 238)' && getComputedStyle($('help').querySelector('.card')).backgroundColor === 'rgb(27, 28, 33)');
  key('Escape'); await wait(50);
  $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
  // Show on Presenter from Check a Card
  $('sExit').click(); await wait(100);
  const win = window.__dbg.G.cards.findIndex(c => $('cardgrid').querySelector('[data-no="' + (window.__dbg.G.cards.indexOf(c) + 1) + '"]').classList.contains('win')) + 1;
  $('cardno').value = win; $('check').click(); await wait(50);
  t.ok('Show on Presenter offered for a winner', !$('showOnStage').hidden);
  $('showOnStage').click(); await wait(150);
  t.ok('Show on Presenter opens the card there', !$('stage').hidden && !$('sCard').hidden && $('sCardT').textContent.startsWith('Card #' + win));
  key('Escape'); await wait(50);
  t.ok('Esc closes it and stays presenting', $('sCard').hidden && !$('stage').hidden);
  $('sExit').click(); await wait(50);
  $('cardno').value = window.__dbg.G.cards.findIndex((c, i) => !$('cardgrid').querySelector('[data-no="' + (i + 1) + '"]').classList.contains('win')) + 1;
  $('check').click(); await wait(50);
  t.ok('not offered for a card without bingo', $('showOnStage').hidden);
}
