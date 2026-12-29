// 3. Keyboard shortcuts (ignored while typing in a field or with Ctrl/Cmd/Alt held).
function flipSwitch(id, name) {
  const el = $(id); el.checked = !el.checked; el.dispatchEvent(new Event('change'));
  flash(name + (el.checked ? ' On' : ' Off'));
}
// A short see-through note for keyboard toggles ("Dark Mode On"), so a key press never goes unseen.
function flash(text) { $('snackText').textContent = text; $('snack').classList.add('show'); clearTimeout(snackTimer); snackTimer = setTimeout(hideSnack, 1800); }
function setHelp(open) { $('help').hidden = !open; if (open) $('helpX').focus(); }
$('sHelp').onclick = () => setHelp(true);
$('helpX').onclick = () => setHelp(false);
$('help').onclick = e => { if (e.target === $('help')) setHelp(false); };
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey || document.body.classList.contains('player')) return;   // no caller shortcuts on a player's card
  const tag = e.target.tagName;
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(tag)) return;
  const k = e.key;
  if (e.defaultPrevented && k !== 'Escape') return;   // a button or tile already used this key
  // Behind Game Setup nothing is called or undone (you couldn't see it happen): calling keys, Auto-Call
  // (it calls straight away), New Game and the tabs wait. Settings and menus still work.
  if (!$('info').hidden && !['Escape', '?', '/'].includes(k) && !'ewrsdfvbcp'.includes(k.toLowerCase())) return;
  if (k === 'Escape') { if (!$('clearAsk').hidden) { setClearAsk(false); e.preventDefault(); } else if (!$('help').hidden) { setHelp(false); e.preventDefault(); } return; }
  if (!$('clearAsk').hidden) { if (k === 'q' || k === 'Q') { e.preventDefault(); newGame(); } return; }
  if (!$('help').hidden && k !== '?' && k !== '/') return;
  if (!$('sCard').hidden && $('sCard').classList.contains('bingo')) return;   // the bingo moment: Back to Calling first
  const lk = k.length === 1 ? k.toLowerCase() : k;   // shortcuts sit under the left hand
  // Space always calls, even when a top-bar or tab button still has focus (closing Controls or Game
  // Setup hands focus back to its button, and Space would press it again). Only a button inside an
  // open menu or pop-up keeps Space, so keyboard users can still press those.
  const inMenu = tag === 'BUTTON' && e.target.closest('#sDrawer, #info, #help, #sCard, #qrBig, #clearAsk');
  if ((k === ' ' && !inMenu) || lk === 'n') { e.preventDefault(); if (!e.repeat) next(); }   // holding the key calls once
  else if (k === 'z' || k === 'Z') { e.preventDefault(); if (!e.repeat && !zDown) zDown = holdStart({}); }
  else if (k === 'q' || k === 'Q') { e.preventDefault(); setClearAsk(true); }
  else if (lk === 'x') { if ($('auto').checked) { e.preventDefault(); setPaused(!paused); flash(paused ? 'Auto-Call Paused' : 'Auto-Call Resumed'); } }
  else if (lk === 'e') { e.preventDefault(); setInfo($('info').hidden); }
  else if ('1234'.includes(k) && k.length === 1) { e.preventDefault(); pickView(['board', 'called', 'cards', 'wins'][+k - 1]); }
  else if (k === '5') { e.preventDefault(); $('sEye').click(); }
  else if (k === '`' || k === '~') { e.preventDefault(); cycleView(); }
  else if (lk === 'r') { if (playerLink()) { e.preventDefault(); showQrBig($('qrBig').hidden); } }
  else if (lk === 's') { e.preventDefault(); flipSwitch('showFacts', 'Fun Facts'); }
  else if (lk === 'a') { e.preventDefault(); flipSwitch('auto', 'Auto-Call'); }
  else if (lk === 'v') { e.preventDefault(); if ($('speak').disabled) flash('Read Aloud isn’t available in this viewer'); else flipSwitch('speak', 'Read Calls Aloud'); }
  else if (lk === 'b') { e.preventDefault(); flipSwitch('sShowCount', 'Show Bingo Count'); }
  else if (lk === 'c') { e.preventDefault(); flipSwitch('chime', 'Chime on Bingo'); }
  else if (lk === 'p') { e.preventDefault(); flipSwitch('sBingoPop', 'Bingo Pop-Up'); }
  else if (lk === 'd') { e.preventDefault(); flipSwitch('sDark', 'Dark Mode'); }
  else if (lk === 'w') { e.preventDefault(); setDrawer($('sDrawer').hidden); if (!$('sDrawer').hidden) $('sDrawerX').focus(); else $('sCtl').focus(); }
  else if (k === '?' || k === '/') { e.preventDefault(); setHelp($('help').hidden); }   // / is ? without Shift
});

