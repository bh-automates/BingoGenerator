// Controls shows each setting's keyboard key beside its name (and on its buttons), and every key shown is
// the one that really flips that setting. Hidden on phones and touch screens, like the other key hints.
// sizes: 1600x900 1300x757 390x844
async function test(t) {
  await setup();
  $('sCtl').click(); await wait(250);
  const rows = [...$('sDrawer').querySelectorAll('.srow')].filter(r => r.offsetParent && r.querySelector('.sname .kh'));
  if (innerWidth <= 600) {
    t.ok('phones: no key hints in Controls', [...$('sDrawer').querySelectorAll('.kh')].every(k => !visible(k)));
    return;
  }
  const want = ['Auto-Call', 'Read Calls Aloud', 'Fun Facts', 'Show Bingo Count', 'Chime on Bingo', 'Bingo Pop-Up', 'Dark Mode'];
  const named = rows.map(r => r.querySelector('.sname').firstChild.textContent.trim());
  t.ok('every on/off setting shows its key', want.every(n => named.includes(n)), named.join(', '));
  t.ok('the hints are visible with a keyboard', rows.every(r => visible(r.querySelector('.kh'))));
  const wrong = [];
  for (const r of rows) {
    const sw = r.querySelector('input.switch'), k = r.querySelector('.sname .kh').textContent;
    if (!sw || sw.disabled) continue;
    const before = sw.checked;
    key(k.toLowerCase()); await wait(60);
    if (sw.checked === before) wrong.push(k + ' → ' + r.querySelector('.sname').firstChild.textContent);
    if (sw.checked !== before) { key(k.toLowerCase()); await wait(60); }   // put it back
  }
  t.ok('each key shown flips that same setting', !wrong.length, wrong.join(' | '));
  t.ok('screen readers hear the setting, not the letter', rows.every(r => r.querySelector('.kh').getAttribute('aria-hidden') === 'true'));
  const btnKeys = {dQr: 'R', sSetup: 'E', undo: 'Z', reset: 'Q'};
  const bad = Object.entries(btnKeys).filter(([id, k]) => { const b = $(id), h = b && b.querySelector('.kh'); return b && b.offsetParent && !(h && h.textContent === k && visible(h)); });
  t.ok('the buttons show their keys too (R, E, Z, Q)', !bad.length, bad.map(b => b[0]).join(', '));
  const spill = [...$('sDrawer').querySelectorAll('.srow, .btn')].filter(e => e.offsetParent && e.scrollWidth > e.clientWidth + 1);
  t.ok('nothing spills out of its row or button', !spill.length, spill.map(e => e.id || e.className).join(', '));
}
