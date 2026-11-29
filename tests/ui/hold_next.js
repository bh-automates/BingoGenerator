// Hold Call Next for 3 seconds: Auto-Call on (or off when it's running). A tap is a normal call,
// a finished hold doesn't also call, the button says so on a second line and never changes size.
// sizes: 390x844 844x390 844x463 1600x900
// budget: 26000
async function test(t) {
  await setup(); await present();
  $('secs').value = 15; $('secs').dispatchEvent(new Event('input'));   // no timed call lands mid-test
  const b = $('sNext');
  const down = () => b.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, button: 0, pointerType: 'mouse'}));
  const up = () => { b.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, button: 0, pointerType: 'mouse'})); b.click(); };
  const sub = () => [...b.querySelectorAll('.nsub > span')].find(s => getComputedStyle(s).visibility === 'visible');
  t.ok('Call Next says to hold it for Auto-Call', sub() && sub().textContent === 'Hold for Auto', sub() && sub().textContent);
  t.ok('the note is no wider than Call Next, so the button keeps its old width (phones on their side have no room)',
    b.querySelector('.nsub').getBoundingClientRect().width <= $('sNextL').getBoundingClientRect().width + 1,
    b.querySelector('.nsub').getBoundingClientRect().width + ' vs ' + $('sNextL').getBoundingClientRect().width);
  t.ok('the note fits on one line inside the button', b.querySelector('.nsub').getBoundingClientRect().height < 20 && b.querySelector('.nsub').getBoundingClientRect().right <= b.getBoundingClientRect().right + 1);
  const nsub = b.querySelector('.nsub'), w0 = nsub.getBoundingClientRect().width, h0 = b.getBoundingClientRect().height;
  down(); await wait(120); up(); await wait(30);
  t.ok('a quick tap calls one picture', count() === 1 && !$('auto').checked, count());
  down(); await wait(800);
  t.ok('while holding, the button fills and a note says to keep holding', b.classList.contains('holding') && /Hold for Auto-Call/.test($('snackText').textContent));
  await wait(500); up(); await wait(30);
  t.ok('letting go early is a normal call', count() === 2 && !$('auto').checked && !b.classList.contains('holding'), count());
  down(); await wait(3150);
  t.ok('holding 3 seconds turns Auto-Call on, and it calls straight away', $('auto').checked && count() === 3 && /Auto-Call On/.test($('snackText').textContent), count());
  up(); await wait(30);
  t.ok('a finished hold does not also call', count() === 3, count());
  t.ok('the countdown and Pause show, and the note now says hold to stop', !$('sCd').hidden && !$('sPause').hidden && sub().textContent === 'Hold to Stop');
  // (on phones the button itself gives Pause some room, as before; the label part never changes)
  const nw = nsub.getBoundingClientRect().width, nh = b.getBoundingClientRect().height;
  t.ok('the label keeps its size and the button its height when Auto-Call turns on', Math.abs(nw - w0) < 1 && Math.abs(nh - h0) < 1, w0 + '/' + h0 + ' -> ' + nw + '/' + nh);
  // the bottom buttons share one height (a phone on its side has no height to spare)
  t.ok('Call Next is no taller than Undo', b.getBoundingClientRect().height <= $('sUndo').getBoundingClientRect().height + 1, b.getBoundingClientRect().height + ' vs ' + $('sUndo').getBoundingClientRect().height);
  t.ok('screen readers hear the visible label and the hold', /^Call Next, hold to stop Auto-Call$/.test(b.getAttribute('aria-label')), b.getAttribute('aria-label'));
  t.ok('the Auto-Call note stays on one line', $('snackText').getBoundingClientRect().height < 30, $('snackText').getBoundingClientRect().height);
  down(); await wait(3150); up(); await wait(30);
  t.ok('holding again turns Auto-Call off without calling', !$('auto').checked && count() === 3 && /Auto-Call Off/.test($('snackText').textContent), count());
  // paused, then held: Auto-Call comes back running, not paused
  $('auto').checked = true; $('auto').dispatchEvent(new Event('change')); await wait(30);
  $('sPause').click(); await wait(30); $('auto').checked = false; $('auto').dispatchEvent(new Event('change')); await wait(30);
  const c1 = count();
  down(); await wait(3150); up(); await wait(30);
  t.ok('a hold after a pause starts Auto-Call running', $('auto').checked && !$('sPause').classList.contains('on') && count() === c1 + 1, count());
  $('auto').checked = false; $('auto').dispatchEvent(new Event('change')); await wait(30);
  // Touch (phones): the hold takes the touch, so no text selection or menu starts
  const tp = () => { const q = b.getBoundingClientRect(); return new Touch({identifier: 1, target: b, clientX: q.left + q.width / 2, clientY: q.top + q.height / 2}); };
  const tStart = () => { const x = tp(); return b.dispatchEvent(new TouchEvent('touchstart', {touches: [x], targetTouches: [x], changedTouches: [x], bubbles: true, cancelable: true})); };
  const tEnd = () => { const x = tp(); return b.dispatchEvent(new TouchEvent('touchend', {touches: [], targetTouches: [], changedTouches: [x], bubbles: true, cancelable: true})); };
  const c2 = count();
  t.ok('a finger on Call Next is taken', tStart() === false && b.classList.contains('holding'));
  b.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, button: 0, pointerType: 'touch'}));
  await wait(100); tEnd(); await wait(30);
  t.ok('a quick finger tap calls exactly once', count() === c2 + 1, c2 + ' -> ' + count());
  tStart(); await wait(3150);
  t.ok('a 3-second finger hold turns Auto-Call on', $('auto').checked && count() === c2 + 2, count());
  t.ok('lifting the finger is taken too (no extra call)', tEnd() === false && count() === c2 + 2, count());
  $('auto').checked = false; $('auto').dispatchEvent(new Event('change')); await wait(30);
  // A finished hold released off the button (no click follows) doesn't swallow the next click
  const c4 = count();
  down(); await wait(3150); b.dispatchEvent(new PointerEvent('pointerleave', {bubbles: true, pointerType: 'mouse'})); await wait(30);
  $('auto').checked = false; $('auto').dispatchEvent(new Event('change')); await wait(30);
  const c5 = count(); down(); await wait(80); up(); await wait(30);
  t.ok('after a hold released off the button, the next click still calls', count() === c5 + 1, c4 + ' / ' + c5 + ' -> ' + count());
  // Holding Space no longer calls picture after picture
  const c3 = count();
  const sp = rep => document.dispatchEvent(new KeyboardEvent('keydown', {key: ' ', repeat: rep, bubbles: true, cancelable: true}));
  sp(false); sp(true); sp(true); sp(true); await wait(30);
  t.ok('holding Space calls once, not once per key repeat', count() === c3 + 1, c3 + ' -> ' + count());
  const arow = [...document.querySelectorAll('#help tr')].find(x => x.querySelector('kbd') && x.querySelector('kbd').textContent === 'A');
  t.ok('the ? list mentions holding Call Next', !!arow && /hold Call Next/.test(arow.textContent), arow && arow.textContent);
  t.ok('Call Next is not selectable and has no long-press menu', getComputedStyle(b).touchAction === 'none' && getComputedStyle(b).userSelect === 'none');
}
