// The caller screen (#stage): opened at start-up on every device; Full Screen is requestFullscreen on
// it, so every pop-up and panel lives inside it.
function openStage() {
  $('stage').hidden = false;
  document.body.style.overflow = 'hidden';
  setDrawer(false);
  document.body.classList.add('presenting');
  renderStage(); drawCountdown();
  requestAnimationFrame(() => { document.body.style.setProperty('--sbar', document.querySelector('.s-bar').offsetHeight + 'px');
                                document.body.style.setProperty('--stop', ($('sTop').offsetHeight + 6) + 'px'); });
  if ($('info').hidden) $('sNext').focus();
  requestAnimationFrame(() => { if (!$('stage').hidden) renderStage(); });
  updateWakeLock();
}
function goFullscreen() { try { const p = $('stage').requestFullscreen && $('stage').requestFullscreen(); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
// Full Screen: the same screen without the browser around it (F toggles). Esc leaves it.
function toggleFull() {
  if (document.fullscreenElement) { try { document.exitFullscreen().catch(() => {}); } catch (e) {} }
  else goFullscreen();
}
function showFullBtn() {
  const on = !!document.fullscreenElement;
  $('sFull').innerHTML = ic(on ? 'full-exit' : 'full') + '<span class="lbl">' + (on ? 'Exit Full Screen' : 'Full Screen') + '</span>';
  $('sFull').setAttribute('aria-label', on ? 'Exit Full Screen' : 'Full Screen');
  $('sFull').hidden = !document.fullscreenEnabled;   // e.g. iPhone Safari has no full screen for pages
}
showFullBtn();
$('sFull').onclick = toggleFull;
$('sSetup').onclick = $('sSetupG').onclick = () => setInfo($('info').hidden);
$('sNext').onclick = () => { if (nHeld) { nHeld = false; return; } next(); };
// Leaving full screen (Esc, the button, a dark phone screen) closes any open pop-up too: the
// browser may take the Esc itself, so the page never sees it.
document.addEventListener('fullscreenchange', () => {
  showFullBtn(); updateWakeLock();
  // Chrome and Edge: Keyboard Lock hands Esc to the page in full screen, so Esc closes the top
  // pop-up first and only leaves full screen when nothing is open (holding Esc always leaves).
  // Other browsers take Esc themselves: leaving full screen then closes any open pop-up too.
  try { if (document.fullscreenElement) { if (navigator.keyboard && navigator.keyboard.lock) navigator.keyboard.lock(['Escape']).catch(() => {}); }
        else if (navigator.keyboard && navigator.keyboard.unlock) navigator.keyboard.unlock(); } catch (err) {}
  if (!document.fullscreenElement) closePresenterPopups();
});
let lastPopupEsc = 0;
// window capture runs before every other key handler: note when Esc lands while a pop-up is open
window.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('stage').hidden && (['sCard', 'qrBig', 'clearAsk', 'help', 'sDrawer', 'info'].some(id => !$(id).hidden))) lastPopupEsc = Date.now(); }, true);
function closePresenterPopups() {
  const open = ['sCard', 'qrBig', 'clearAsk', 'help', 'sDrawer', 'info'].filter(id => !$(id).hidden);
  if (!$('info').hidden) setInfo(false);
  if (!$('sCard').hidden) hideStageCard();
  if (!$('qrBig').hidden) showQrBig(false);
  if (!$('clearAsk').hidden) setClearAsk(false);
  if (!$('help').hidden) setHelp(false);
  if (!$('sDrawer').hidden) setDrawer(false);
  return open.length > 0;
}
document.addEventListener('keydown', e => {
  // e.defaultPrevented: another handler already used this key (e.g. Esc closed a pop-up)
  if (e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented || !$('help').hidden || !$('clearAsk').hidden) return;
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
  if (document.body.classList.contains('player')) return;   // a player card has its own Esc (menu, picker)
  if (!$('sCard').hidden && $('sCard').classList.contains('bingo') && e.key !== 'Escape') return;   // bingo moment: Back to Calling first
  if (e.key === 'f' || e.key === 'F') { e.preventDefault(); toggleFull(); }
  // Esc that no pop-up used: leave full screen (with Keyboard Lock the browser no longer does it)
  else if (e.key === 'Escape' && document.fullscreenElement && ['sCard', 'qrBig', 'clearAsk', 'help', 'sDrawer', 'info', 'sTip'].every(id => $(id).hidden)) {
    e.preventDefault(); try { document.exitFullscreen().catch(() => {}); } catch (err) {}
  }
});

