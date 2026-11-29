// Keyboard (left hand): Space / N call, Z undoes, X pauses, Q asks before clearing, S Controls, G / I Game Setup,
// A / V / B / C / P / D / E toggle Auto-Call, Read Aloud, Bingo Count, Chime, Bingo Pop-Up, Fun Facts and Dark Mode
// with a short note.
async function test(t) {
  await setup();
  callFirst(4);
  key('z'); t.ok('Z undoes the last call', count() === 3, count());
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
  t.ok('D toggles Fun Facts', flip('d', 'showFacts', 'bingo-caller:facts'));
  t.ok('B toggles Show Bingo Count', flip('b', 'sShowCount', 'bingo-caller:stageShowCount'));
  t.ok('C toggles Chime on Bingo', flip('c', 'chime', 'bingo-caller:chime'));
  t.ok('P toggles Bingo Pop-Up', flip('p', 'sBingoPop', 'bingo-caller:bingoPop'));
  key('e'); t.ok('E turns Dark Mode on', $('stage').classList.contains('dark')); key('e');
  t.ok('E turns it off again', !$('stage').classList.contains('dark'));
  key('s'); t.ok('S opens Controls', !$('sDrawer').hidden); key('s'); t.ok('S closes Controls', $('sDrawer').hidden);
  key('g'); t.ok('G opens Game Setup', !$('info').hidden);
  key('a'); key('e'); key('d'); t.ok('toggles wait behind Game Setup', !$('auto').checked && !$('stage').classList.contains('dark') && $('showFacts').checked);
  key('g'); t.ok('G closes Game Setup', $('info').hidden);
  key('i'); t.ok('I opens Game Setup', !$('info').hidden); key('i');
  const rows = [...$('help').querySelectorAll('kbd')].map(k => k.textContent).join(' ');
  t.ok('the ? list shows the new keys', ['V', 'X', 'G', 'I', 'A', 'B', 'C', 'P', 'D', 'S', 'E'].every(k => rows.split(' ').includes(k)), rows);
}
