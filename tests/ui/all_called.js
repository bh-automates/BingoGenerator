// When every picture is called, Undo becomes the big green "Hold for Reset" button and Call Next
// shrinks to a white button with light gray text. Undoing one call brings the normal bar back.
// sizes: 390x844 844x390 1600x900 568x300
// budget: 14000
async function test(t) {
  await setup();
  const u = $('sUndo'), n = $('sNext'), bar = document.querySelector('.stage .s-bar');
  u.style.transition = n.style.transition = 'none';   // read colours as they land (the test clock skips transitions)
  const total = boardNames().length;
  callFirst(total - 1); $('sNext').click(); await wait(400);
  const barH0 = bar.offsetHeight;
  t.ok('every picture is called', count() === total, count() + '/' + total);
  t.ok('the bar switches to its all-called look', bar.classList.contains('done'));
  const lbl = u.querySelector('.ul');
  t.ok('Undo says Hold for Reset', !!lbl && visible(lbl) && /Hold for Reset/.test(lbl.textContent), lbl && lbl.textContent);
  t.ok('its label is on one line, not cut off', !!lbl && lbl.scrollWidth <= lbl.clientWidth + 1 && lbl.getBoundingClientRect().height < 30, lbl && lbl.getBoundingClientRect().height);
  t.ok('its aria-label says Hold for Reset', /Hold for Reset/.test(u.getAttribute('aria-label')), u.getAttribute('aria-label'));
  const ub = getComputedStyle(u).backgroundColor, nb = getComputedStyle(n).backgroundColor, nc = getComputedStyle(n).color;
  const rgb = s => (s.match(/[\d.]+/g) || []).map(Number);
  const [ur, ug, ubl] = rgb(ub);
  t.ok('Hold for Reset is green', ug > ur + 40 && ug > ubl + 30, ub);
  t.ok('Call Next is white', rgb(nb).slice(0, 3).every(v => v >= 250), nb);
  const [cr, cg, cb] = rgb(nc);
  t.ok('Call Next text is light gray', Math.abs(cr - cg) < 12 && Math.abs(cg - cb) < 12 && cr > 140 && cr < 215, nc);
  t.ok('Call Next is off', n.disabled);
  t.ok('Hold for Reset is wider than Call Next', u.getBoundingClientRect().width > n.getBoundingClientRect().width + 20, Math.round(u.getBoundingClientRect().width) + ' vs ' + Math.round(n.getBoundingClientRect().width));
  t.ok('the bar buttons stay on screen and apart', inView(u) && inView(n) && overlaps(['sNext', 'sUndo', 'sPause']) === 0);
  // holding opens the usual Clear the Boards? prompt (still two steps)
  u.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, button: 0, pointerType: 'mouse'}));
  await wait(800);
  t.ok('holding fills the button and says Hold for Reset', u.classList.contains('holding') && /Hold for Reset/.test($('snackText').textContent), $('snackText').textContent);
  await wait(2400);
  u.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, button: 0, pointerType: 'mouse'})); u.click(); await wait(30);
  t.ok('a 3-second hold opens Clear the Boards? without undoing', !$('clearAsk').hidden && count() === total);
  $('clearAskNo').click(); await wait(30);
  // a tap still undoes, and the normal bar comes back without the bar changing height
  u.click(); await wait(300);
  t.ok('a tap still undoes one call', count() === total - 1, count());
  t.ok('then the normal bar is back', !bar.classList.contains('done') && !n.disabled && !visible(lbl) && getComputedStyle(u).backgroundColor !== ub);
  t.ok('the bar keeps its height either way', Math.abs(bar.offsetHeight - barH0) <= 1, barH0 + ' -> ' + bar.offsetHeight);
  $('sNext').click(); await wait(400);   // all called again
  // Dark Mode: still green, and Call Next stays quiet (dark, dim text) instead of a bright white block
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change')); await wait(200);
  const [dr, dg, db] = rgb(getComputedStyle(u).backgroundColor), [nr] = rgb(getComputedStyle(n).backgroundColor);
  t.ok('in Dark Mode Hold for Reset is still green', $('stage').classList.contains('dark') && dg > dr + 40 && dg > db + 30, getComputedStyle(u).backgroundColor);
  t.ok('in Dark Mode Call Next is dark, not white', nr < 60, getComputedStyle(n).backgroundColor);
}
