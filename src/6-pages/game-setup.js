// Game setup panel: which set is loaded, printing and info (kept off the calling screen)
function setInfo(open, quiet) { $('info').hidden = !open; $('sSetup').setAttribute('aria-expanded', open); if (open) setDrawer(false); if (open && !quiet) $('infoX').focus(); if (!open) fileError(''); }
// Closing Game Setup returns to the calling screen with focus on Controls (where its button lives).
$('infoClose').onclick = $('infoX').onclick = () => { setInfo(false); $('sCtl').focus(); };
document.addEventListener('keydown', e => {   // Esc closes Game Setup when it's the top layer
  if (e.key !== 'Escape' || $('info').hidden || e.defaultPrevented || ['help', 'clearAsk', 'qrBig', 'sCard'].some(id => !$(id).hidden)) return;
  e.preventDefault(); setInfo(false); $('sCtl').focus();
});

