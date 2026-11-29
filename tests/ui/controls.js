// Controls: pause button state, and the settings live in the Controls drawer with Call Settings
// and Game Settings folding up (remembered).
async function test(t) {
  await setup();
  t.ok('pause is hidden while Auto-Call is off', $('sPause').hidden);
  $('auto').click(); t.ok('pause shows with Auto-Call', !$('sPause').hidden);
  $('sPause').click(); t.ok('pause switches to Resume', $('sPause').getAttribute('aria-label') === 'Resume Auto-Call');
  $('sPause').click(); $('auto').click();
  t.ok('settings live in the Controls drawer', $('dCall').contains($('callBody')) && $('dGame').contains($('gameBody')));
  $('sCtl').click(); await wait(50);
  const togs = [...$('sDrawer').querySelectorAll('.tog')];
  t.ok('Call Settings and Game Settings fold up', togs.map(b => b.textContent.trim()).join('|') === 'Call Settings|Game Settings');
  const tri = togs[1].querySelector('.tri'), r = togs[1].getBoundingClientRect();
  t.ok('fold arrow on the right', tri.getBoundingClientRect().left > r.left + r.width / 2);
  togs[1].click(); await wait(30);
  t.ok('Game Settings collapses', getComputedStyle($('gameBody')).display === 'none' && togs[1].getAttribute('aria-expanded') === 'false');
  t.ok('collapse is remembered', JSON.parse(localStorage.getItem('bingo-caller:collapsed')).game === true);
  togs[1].click(); await wait(30);
  t.ok('Game Settings expands again', getComputedStyle($('gameBody')).display !== 'none');
  t.ok('"Show Bingo Count" shows', getComputedStyle($('sShowCount').closest('label')).display !== 'none');
  t.ok('old separate view is gone', !visible(document.querySelector('main')) && !visible(document.querySelector('header.topbar')));
}
