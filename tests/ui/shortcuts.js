// Keyboard (left hand): Space / N call, Z undoes, X pauses, Q asks before clearing, W Controls, E Game Setup,
// A / V / B / C / P / S / D toggle Auto-Call, Read Aloud, Bingo Count, Chime, Bingo Pop-Up, Fun Facts and Dark Mode
// with a short note.
async function test(t) {
  await setup();
  callFirst(4);
  key('z'); document.dispatchEvent(new KeyboardEvent('keyup', {key: 'z', bubbles: true})); t.ok('Z undoes the last call', count() === 3, count());
  key('u'); t.ok('U no longer undoes', count() === 3, count());
  key('q'); t.ok('Q opens "Clear the boards?"', !$('clearAsk').hidden);
  t.ok('Q alone does not clear', count() === 3);
  key(' '); t.ok('other keys do nothing while it is open', count() === 3);
  key('Escape'); t.ok('Esc closes it', $('clearAsk').hidden);
  key('q'); $('clearAskX').click(); t.ok('x closes it', $('clearAsk').hidden && count() === 3);
  key('q'); key('q'); t.ok('Q twice clears the boards', count() === 0 && $('clearAsk').hidden);
  callFirst(2); key('q'); $('clearAskGo').click(); t.ok('Clear Boards clears', count() === 0);
  $('chime').checked = false;
  key('n'); key(' '); key('n'); t.ok('N and Space call', count() === 3);
  key('x'); t.ok('X does nothing while Auto-Call is off', $('sPause').hidden);
  key('a'); t.ok('A turns Auto-Call on', $('auto').checked && /Auto-Call On/.test($('snackText').textContent) && $('snack').classList.contains('show'));
  key('x'); t.ok('X pauses', $('sPause').getAttribute('aria-pressed') === 'true');
  key('x'); t.ok('X resumes', $('sPause').getAttribute('aria-pressed') === 'false');
  key('a'); t.ok('A turns Auto-Call off', !$('auto').checked);
  const flip = (k, id, store) => { const was = $(id).checked; key(k); const ok = $(id).checked !== was && (!store || localStorage.getItem(store) === String(!was)); key(k); return ok && $(id).checked === was; };
  const c0 = count();
  t.ok('V toggles Read Calls Aloud (and never calls)', flip('v', 'speak') && count() === c0);
  t.ok('S toggles Fun Facts', flip('s', 'showFacts', 'bingo-caller:facts'));
  t.ok('B toggles Show Bingo Count', flip('b', 'sShowCount', 'bingo-caller:stageShowCount'));
  t.ok('C toggles Chime on Bingo', flip('c', 'chime', 'bingo-caller:chime'));
  t.ok('P toggles Bingo Pop-Up', flip('p', 'sBingoPop', 'bingo-caller:bingoPop'));
  key('d'); t.ok('D turns Dark Mode on', $('stage').classList.contains('dark')); key('d');
  t.ok('D turns it off again', !$('stage').classList.contains('dark'));
  key('w'); t.ok('W opens Controls', !$('sDrawer').hidden); key('w'); t.ok('W closes Controls', $('sDrawer').hidden);
  key('e'); t.ok('E opens Game Setup', !$('info').hidden);
  const n1 = count(); key(' '); key('n'); key('z'); key('a'); key('q'); key('1');
  t.ok('calling keys, Auto-Call, New Game and tabs wait behind Game Setup', count() === n1 && !$('auto').checked && $('clearAsk').hidden && !$('info').hidden);
  key('d'); t.ok('D (Dark Mode) works on Game Setup', $('stage').classList.contains('dark')); key('d');
  key('s'); t.ok('S (Fun Facts) works on Game Setup', !$('showFacts').checked); key('s');
  key('r'); t.ok('R shows the big QR code over Game Setup', !$('qrBig').hidden); key('r');
  t.ok('R again closes it, Game Setup still open', $('qrBig').hidden && !$('info').hidden);
  key('e'); t.ok('E closes Game Setup', $('info').hidden);
  key('i'); key('g'); t.ok('I and G no longer open Game Setup', $('info').hidden);
  key('r'); t.ok('R shows the big QR code', !$('qrBig').hidden && !!$('qrBigCode').querySelector('svg')); key('r'); t.ok('R again closes it', $('qrBig').hidden);
  const pressed = () => ['sViewBoard', 'sViewCalled', 'sViewCards', 'sViewWins'].find(id => $(id).getAttribute('aria-pressed') === 'true');
  key('1'); const t1 = pressed(); key('2'); const t2 = pressed(); key('3'); const t3 = pressed(); key('4'); const t4 = pressed();
  t.ok('1-4 pick Master, Called, Cards, Winners', [t1, t2, t3, t4].join() === 'sViewBoard,sViewCalled,sViewCards,sViewWins', [t1, t2, t3, t4].join());
  key('5'); t.ok('5 hides the tabs panel', $('sStatus').hidden); key('5'); t.ok('5 shows it again', !$('sStatus').hidden);
  key('/'); t.ok('/ opens the list too', !$('help').hidden); key('/'); t.ok('/ closes it', $('help').hidden);
  const calling = [...$('help').querySelectorAll('tr')]; const ci = calling.findIndex(r => /Calling/.test(r.textContent)), pi = calling.findIndex(r => /Bingo Pop-Up/.test(r.textContent));
  t.ok('Bingo Pop-Up is in the Calling group', ci > 0 && pi > ci);
  const rows = [...$('help').querySelectorAll('kbd')].map(k => k.textContent).join(' ');
  t.ok('the ? list shows the new keys', ['V', 'X', 'W', 'E', 'R', 'A', 'B', 'C', 'P', 'S', 'D'].every(k => rows.split(' ').includes(k)), rows);
  // Closing Controls or Game Setup leaves focus on the Controls button: Space must still call, not reopen it.
  // (Returning false means the key was taken, so the browser won't also press the focused button.)
  for (const [btn, menu] of [['sCtl', 'sDrawer'], ['sViewCalled', 'sDrawer']]) {
    $(btn).click(); if (btn !== 'sViewCalled') $(btn).click(); $(btn).focus();
    const before = count(), taken = !key(' ', $(btn));
    t.ok('Space on the focused ' + btn + ' calls and leaves its menu shut', taken && count() === before + 1 && $(menu).hidden, [taken, before, count(), $(menu).hidden].join());
  }
  key('w'); $('sDrawerX').focus();
  t.ok('Space on a button inside Controls is left to that button', key(' ', $('sDrawerX')) && !$('sDrawer').hidden);
  key('Escape');
  key('e'); key('Escape'); const nE = count();
  t.ok('after Esc closes Game Setup, Space calls', !key(' ', document.activeElement) && count() === nE + 1 && $('info').hidden && $('sDrawer').hidden);
}
