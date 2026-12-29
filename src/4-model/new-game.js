$('reset').onclick = () => {      // two taps: pop-up confirm dialogs are blocked in some viewers
  // Both labels sit in the same spot (the wider one sets the width), so the button never moves.
  const arm = on => { $('reset').classList.toggle('armed', on); $('reset').setAttribute('aria-label', on ? 'Clear Boards? Tap again to confirm' : 'New Game'); };
  if (!armed) { arm(true); armed = setTimeout(() => { armed = null; arm(false); }, 3000); return; }
  clearTimeout(armed); armed = null; arm(false);
  newGame();
};
function newGame() {
  setClearAsk(false);
  stopAuto(); called = []; prevWinners = new Set(); $('toast').classList.remove('show');
  sceneIx = (sceneIx + 1) % Math.max(1, T.scenes.length); factRound++; save(); showScene();
  render(false);
  if (!$('stage').hidden) { setDrawer(false); renderStage(); $('sNext').focus(); }
}
// Q asks first; Q again (or Clear Boards) clears. x, Cancel or Esc closes.
function setClearAsk(open) { $('clearAsk').hidden = !open; if (open) $('clearAskGo').focus(); }
$('clearAskGo').onclick = newGame;
$('sNow').addEventListener('click', e => { if (e.target.closest('#sRestore')) restoreLast(); });   // Restore on the start screen
$('clearAskX').onclick = $('clearAskNo').onclick = () => setClearAsk(false);
$('clearAsk').onclick = e => { if (e.target === $('clearAsk')) setClearAsk(false); };
