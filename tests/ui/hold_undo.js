// Hold Undo for 3 seconds: the "Clear the Boards?" prompt (New Game on phones, which have no Q key).
// A short press is still a normal Undo, and a finished hold doesn't also undo.
// sizes: 390x844 1600x900
// budget: 12000
async function test(t) {
  await setup();
  const u = $('sUndo');
  const down = () => u.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, button: 0, pointerType: 'touch'}));
  const up = () => { u.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, button: 0, pointerType: 'touch'})); u.click(); };
  callFirst(4);
  // a quick tap: normal Undo
  down(); await wait(150); up(); await wait(30);
  t.ok('a quick tap still undoes', count() === 3 && $('clearAsk').hidden, count());
  // letting go after 1.5 seconds: Undo, no prompt, bar stops
  down(); await wait(800);
  t.ok('while holding, the button fills and a note says to keep holding', u.classList.contains('holding') && /Hold for New Game/.test($('snackText').textContent));
  await wait(700); up(); await wait(30);
  t.ok('letting go early is a normal Undo', count() === 2 && $('clearAsk').hidden && !u.classList.contains('holding'), count());
  // a full 3-second hold: the prompt, and no Undo
  down(); await wait(3100);
  t.ok('holding 3 seconds opens Clear the Boards?', !$('clearAsk').hidden && document.activeElement === $('clearAskGo'));
  up(); await wait(30);
  t.ok('a finished hold does not also undo', count() === 2, count());
  t.ok('nothing is cleared until Clear Boards is tapped', count() === 2);
  $('clearAskGo').click(); await wait(50);
  t.ok('Clear Boards starts a new game', count() === 0 && $('clearAsk').hidden);
  t.ok('Undo is off with nothing to undo, so no hold either', u.disabled);
  t.ok('the long-press menu and text selection are off', getComputedStyle(u).touchAction === 'none' && getComputedStyle(u).userSelect === 'none');
}
