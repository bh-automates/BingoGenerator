// Normal-view controls: pause button state, section order, and that the real settings move
// into the presenter's Controls drawer and back.
async function test(t) {
  await setup();
  t.ok('pause is disabled while Auto-call is off', $('pause').disabled);
  $('auto').click(); t.ok('pause enables with Auto-call', !$('pause').disabled);
  $('pause').click(); t.ok('pause switches to Resume', $('pause').getAttribute('aria-label') === 'Resume Auto-Call');
  $('pause').click(); $('auto').click();
  const groups = [...document.querySelectorAll('.tog')].map(b => b.textContent.trim());
  t.ok('sections in order', JSON.stringify(groups) === JSON.stringify(['Call Settings', 'Game Settings', 'Called So Far', 'Check a Card', 'All Cards', 'Winners, in Order', 'Master Board']), groups.join(' | '));
  document.querySelector('.tog[data-sec=game]').click();
  t.ok('Game settings collapses', $('gameBody').hidden);
  await present(); $('sCtl').click();
  t.ok('settings move into the drawer', $('dCall').contains($('callBody')) && $('dGame').contains($('gameBody')));
  t.ok('collapsed settings still show in the drawer', getComputedStyle($('gameBody')).display !== 'none');
  t.ok('"Show bingo count" shows in the drawer', getComputedStyle($('sShowCount').closest('label')).display !== 'none');
  $('sExit').click();
  t.ok('Exit closes the open drawer first', $('sDrawer').hidden && !$('stage').hidden);
  $('sExit').click();
  t.ok('settings move back on exit', !$('sDrawer').contains($('callBody')));
  t.ok('"Show bingo count" hidden in the normal view', getComputedStyle($('sShowCount').closest('label')).display === 'none');
}
