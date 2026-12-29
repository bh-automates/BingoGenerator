function setDrawer(open) { $('sDrawer').hidden = !open; $('sCtl').setAttribute('aria-expanded', open); if (open && !$('info').hidden) setInfo(false); }
$('sCtl').onclick = () => setDrawer($('sDrawer').hidden);
// Esc closes the Controls drawer (or a picture-name tip).
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || $('stage').hidden || !$('help').hidden || !$('clearAsk').hidden || !$('qrBig').hidden || !$('sCard').hidden) return;
  if (!$('sDrawer').hidden) { e.stopImmediatePropagation(); e.preventDefault(); setDrawer(false); $('sCtl').focus(); }
  else if (!$('sTip').hidden) { e.stopImmediatePropagation(); e.preventDefault(); $('sTip').hidden = true; }
}, true);
$('sDrawerX').onclick = () => { setDrawer(false); $('sCtl').focus(); };
// "· # cards have bingo" on the presenter count line can be turned off (remembered).
$('sBingoPop').checked = store.get('bingoPop');
$('sBingoPop').onchange = () => store.set('bingoPop', $('sBingoPop').checked);
$('sDark').checked = store.get('dark');
const applyDark = () => $('stage').classList.toggle('dark', $('sDark').checked);
$('sDark').onchange = () => { store.set('dark', $('sDark').checked); applyDark(); };
applyDark();
$('sShowCount').checked = store.get('showCount');
$('sShowCount').onchange = () => { store.set('showCount', $('sShowCount').checked); renderStageStatus(); };
