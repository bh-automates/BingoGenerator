// Hold Undo for 3 seconds: the "Clear the Boards?" prompt (New Game on phones, which have no Q key).
// A short press is still a normal Undo, and a finished hold doesn't also undo.
// sizes: 390x844 1600x900
// budget: 24000
async function test(t) {
  await setup();
  const u = $('sUndo');
  const down = () => u.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, button: 0, pointerType: 'mouse'}));
  const up = () => { u.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, button: 0, pointerType: 'mouse'})); u.click(); };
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
  // Z works the same way
  const zDown = (repeat = false) => document.dispatchEvent(new KeyboardEvent('keydown', {key: 'z', repeat, bubbles: true, cancelable: true}));
  const zUp = () => document.dispatchEvent(new KeyboardEvent('keyup', {key: 'z', bubbles: true}));
  callFirst(4);
  zDown(); t.ok('Z waits until you let go', count() === 4); zUp(); await wait(30);
  t.ok('a quick Z undoes once', count() === 3, count());
  zDown(); zDown(true); zDown(true); zDown(true); await wait(600);
  t.ok('holding Z does not repeat-undo, and the Undo button fills', count() === 3 && u.classList.contains('holding'), count());
  zUp(); await wait(30);
  t.ok('letting go of Z early is one Undo', count() === 2 && $('clearAsk').hidden, count());
  zDown(); await wait(3100);
  t.ok('holding Z 3 seconds opens Clear the Boards?', !$('clearAsk').hidden);
  zUp(); await wait(30);
  t.ok('and does not also undo', count() === 2, count());
  $('clearAskNo').click(); await wait(30);
  // Touch (phones): the hold takes the touch, so the phone can't start a text selection or menu
  const tp = () => { const r = u.getBoundingClientRect(); return new Touch({identifier: 1, target: u, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2}); };
  const tStart = () => { const x = tp(); return u.dispatchEvent(new TouchEvent('touchstart', {touches: [x], targetTouches: [x], changedTouches: [x], bubbles: true, cancelable: true})); };
  const tEnd = () => { const x = tp(); return u.dispatchEvent(new TouchEvent('touchend', {touches: [], targetTouches: [], changedTouches: [x], bubbles: true, cancelable: true})); };
  const tMoveOff = () => { const x = new Touch({identifier: 1, target: u, clientX: 5, clientY: 5}); u.dispatchEvent(new TouchEvent('touchmove', {touches: [x], targetTouches: [x], changedTouches: [x], bubbles: true, cancelable: true})); };
  callFirst(4); const c0 = count();
  const notTaken = tStart();
  t.ok('a finger on Undo is taken (no text selection or phone menu)', notTaken === false && u.classList.contains('holding'));
  u.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, button: 0, pointerType: 'touch'}));
  await wait(100); tEnd(); await wait(30);
  t.ok('a quick tap undoes exactly once', count() === c0 - 1, c0 + ' -> ' + count());
  tStart(); await wait(3100);
  t.ok('a 3-second finger hold opens Clear the Boards?', !$('clearAsk').hidden);
  t.ok('releasing the finger is taken too (no tap lands on the prompt)', tEnd() === false && !$('clearAsk').hidden && count() === c0 - 1, count());
  $('clearAskNo').click(); await wait(30);
  tStart(); await wait(500); tMoveOff(); await wait(30); tEnd(); await wait(30);
  t.ok('sliding off the button cancels without undoing', count() === c0 - 1 && !u.classList.contains('holding'), count());
  t.ok('the call buttons are not selectable', getComputedStyle(document.querySelector('.stage .s-bar')).userSelect === 'none');
  const zrow = [...document.querySelectorAll('#help tr')].find(r => r.querySelector('kbd') && r.querySelector('kbd').textContent === 'Z');
  t.ok('the ? list says Z can be held to clear all', !!zrow && /hold button 3s/.test(zrow.textContent) && /clear all/.test(zrow.textContent), zrow && zrow.textContent);
  t.ok('the long-press menu and text selection are off', getComputedStyle(u).touchAction === 'none' && getComputedStyle(u).userSelect === 'none');
}
