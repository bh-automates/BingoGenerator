const pickView = v => { const was = sShow; sView = v; sShow = true; store.set('view', v); store.set('viewShown', true); renderStageStatus(); if (!was) refitCall(); };
// ` or ~ steps through 1-5: Master, Called, Cards, Winners, panel hidden, then Master again.
function cycleView() {
  if (!sShow) pickView(VIEWS[0]);
  else if (sView === VIEWS[VIEWS.length - 1]) $('sEye').click();
  else pickView(VIEWS[VIEWS.indexOf(sView) + 1] || VIEWS[0]);
}
$('sViewCards').onclick = () => pickView('cards');
$('sViewWins').onclick = () => pickView('wins');
$('sViewBoard').onclick = () => pickView('board');
$('sViewCalled').onclick = () => pickView('called');
// Showing or hiding the panel changes the call area's size: fit the picture and recent calls again.
const refitCall = () => { fitName(); fitFact(); fitHalo(); placeRecent(); requestAnimationFrame(() => { fitHalo(); placeRecent(); }); };
$('sEye').onclick = () => { sShow = !sShow; store.set('viewShown', sShow); renderStageStatus(); refitCall(); };
// Re-fit when the window or panel changes size (e.g. the Controls drawer opens).
let fitQueued = false;
if ('ResizeObserver' in window) new ResizeObserver(() => { if (fitQueued) return; fitQueued = true; requestAnimationFrame(() => { fitQueued = false; renderStageStatus(); }); }).observe($('sStatus'));

