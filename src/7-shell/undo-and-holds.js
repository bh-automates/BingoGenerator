function undo() { if (!called.length) return; called.pop(); save(); render(false); hideSnack(); }
$('undo').onclick = $('sUndo').onclick = undo;
// Hold Undo for 3 seconds: the "Clear the Boards?" prompt (New Game). Phones have no Q key, and
// New Game sits at the bottom of Controls. The button fills with red while you hold, and a short
// note says to keep holding. Letting go early is a normal Undo; a finished hold doesn't also undo.
// It still needs the Clear Boards tap, so it stays a two-step action.
const HOLD_MS = 3000;
let holdT = 0, holdHintT = 0, held = false;
function holdStart(e) {
  if ($('sUndo').disabled || e.button > 0) return false;
  held = false; clearTimeout(holdT); clearTimeout(holdHintT);
  $('sUndo').classList.add('holding');
  holdHintT = setTimeout(() => flash(called.length === ALL.length ? 'Hold for Reset…' : 'Hold for New Game…'), 500);
  holdT = setTimeout(() => {
    held = true; holdEnd(); hideSnack(); setClearAsk(true);
    try { if (navigator.vibrate) navigator.vibrate(30); } catch (err) {}
  }, HOLD_MS);
  return true;
}
function holdEnd() { clearTimeout(holdT); clearTimeout(holdHintT); $('sUndo').classList.remove('holding'); }
// Mouse and pen: pointer events, and the click that follows undoes (unless the hold finished).
$('sUndo').addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') { held = false; holdStart(e); } });
['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => $('sUndo').addEventListener(ev, e => { if (e.pointerType !== 'touch') holdEnd(); }));
$('sUndo').addEventListener('contextmenu', e => e.preventDefault());   // no long-press menu on phones
$('sUndo').onclick = () => { if (held) { held = false; return; } undo(); };
// Touch: phones treat a long press as "select text" or "open a menu" and cancel the pointer, so the
// hold never finished. Taking the touch (preventDefault on touchstart) stops that; it also stops the
// click, so a short tap undoes on touchend. Sliding off the button cancels without undoing.
let touchHold = false;
$('sUndo').addEventListener('touchstart', e => {
  if ($('sUndo').disabled) return;
  e.preventDefault(); touchHold = holdStart({});
}, {passive: false});
$('sUndo').addEventListener('touchmove', e => {
  if (!touchHold) return;
  const p = e.touches[0], r = $('sUndo').getBoundingClientRect();
  if (p && (p.clientX < r.left || p.clientX > r.right || p.clientY < r.top || p.clientY > r.bottom)) { touchHold = false; holdEnd(); }
}, {passive: true});
$('sUndo').addEventListener('touchend', e => {
  e.preventDefault();
  if (!touchHold) { held = false; return; }
  touchHold = false; holdEnd();
  if (held) held = false; else undo();
});
$('sUndo').addEventListener('touchcancel', () => { touchHold = false; holdEnd(); });
// Hold Call Next for 3 seconds: Auto-Call on (it calls straight away, as the switch does), or off
// if it's already running. A tap is a normal call; a finished hold doesn't also call. Same touch
// handling as Undo, so phones don't start a text selection mid-hold.
let nHoldT = 0, nHintT = 0, nHeld = false, nTouch = false;
function nextHoldStart(e) {
  if ($('sNext').disabled || e.button > 0) return false;
  nHeld = false; clearTimeout(nHoldT); clearTimeout(nHintT);
  $('sNext').classList.add('holding');
  const on = $('auto').checked;
  nHintT = setTimeout(() => flash(on ? 'Hold to Stop Auto-Call…' : 'Hold for Auto-Call…'), 500);
  nHoldT = setTimeout(() => {
    nHeld = true; nextHoldEnd();
    if (!on && paused) setPaused(false);
    $('auto').checked = !on; $('auto').dispatchEvent(new Event('change'));
    flash(on ? 'Auto-Call Off' : 'Auto-Call On · ' + $('secs').value + 's');
    try { if (navigator.vibrate) navigator.vibrate(30); } catch (err) {}
  }, HOLD_MS);
  return true;
}
function nextHoldEnd() { clearTimeout(nHoldT); clearTimeout(nHintT); $('sNext').classList.remove('holding'); }
// A hold that ended off the button leaves no click to clear nHeld, so each new press clears it.
$('sNext').addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') { nHeld = false; nextHoldStart(e); } });
$('sNext').addEventListener('keydown', e => { if (e.key === 'Enter' && e.repeat) e.preventDefault(); });   // holding Enter calls once
['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => $('sNext').addEventListener(ev, e => { if (e.pointerType !== 'touch') nextHoldEnd(); }));
$('sNext').addEventListener('contextmenu', e => e.preventDefault());
$('sNext').addEventListener('touchstart', e => { if ($('sNext').disabled) return; e.preventDefault(); nTouch = nextHoldStart({}); }, {passive: false});
$('sNext').addEventListener('touchmove', e => {
  if (!nTouch) return;
  const p = e.touches[0], r = $('sNext').getBoundingClientRect();
  if (p && (p.clientX < r.left || p.clientX > r.right || p.clientY < r.top || p.clientY > r.bottom)) { nTouch = false; nextHoldEnd(); }
}, {passive: true});
$('sNext').addEventListener('touchend', e => {
  e.preventDefault();
  if (!nTouch) { nHeld = false; return; }
  nTouch = false; nextHoldEnd();
  if (nHeld) nHeld = false; else next();
});
$('sNext').addEventListener('touchcancel', () => { nTouch = false; nextHoldEnd(); });
// Z works the same way: a press undoes when you let go; holding Z 3 seconds opens the prompt.
// Key repeat is ignored, so holding Z never undoes call after call.
let zDown = false;
function zRelease(cancel) {
  if (!zDown) return; zDown = false; holdEnd();
  if (held) held = false; else if (!cancel) undo();
}
document.addEventListener('keyup', e => { if (e.key === 'z' || e.key === 'Z') zRelease(false); });
window.addEventListener('blur', () => zRelease(true));   // switched away mid-hold: no undo
