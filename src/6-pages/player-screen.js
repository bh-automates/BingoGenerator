let pickSlot = 0;
function openPicker(k = 0) {
  pickSlot = k; setPMenu(false);
  const other = PL.slots[k ? 0 : 1];
  $('pPickT').textContent = k ? 'Choose a Second Card' : 'Choose Your Card';
  $('pPickP').textContent = k ? 'Play two cards side by side with your phone held sideways.' : 'Use the number on your printed card or the one the caller gave you, or pick one at random.';
  $('pNums').innerHTML = G.cards.map((_, i) => { const no = i + 1, sel = PL.slots[k] && PL.slots[k].no === no, taken = k && other && other.no === no;
    return '<button type="button" data-no="' + no + '"' + (sel ? ' class="sel"' : '') + (taken ? ' disabled' : '') + '>' + no + '</button>'; }).join('');
  $('pPickX').hidden = !PL.slots.length; $('pPick').hidden = false;
}
// Card Options: Full Screen, a second card, the card title on/off, Clear Marks.
function setPMenu(open) {
  $('pMenu').hidden = !open; $('pMenuBtn').setAttribute('aria-expanded', open); $('pMenuBtn').classList.toggle('on', open);
  if (open) showPFull();
}
function showPFull() {
  const on = !!document.fullscreenElement;
  $('pFull').innerHTML = ic(on ? 'full-exit' : 'full') + '<span>' + (on ? 'Exit Full Screen' : 'Full Screen') + '</span>';
  $('pFull').hidden = !document.fullscreenEnabled;   // iPhone Safari has no full screen for pages
}
// Double tap to unmark: a tap marks; a tapped square that's already marked waits for a second tap,
// so a slip of the finger can't unmark a called square.
let lastTap = null, nudgeT = 0;
function playerTap(k, i) {
  const sl = PL.slots[k]; if (!sl) return;
  if (!sl.marks.has(i)) { sl.marks.add(i); lastTap = null; }
  else if (lastTap && lastTap.k === k && lastTap.i === i && Date.now() - lastTap.t < 450) { sl.marks.delete(i); lastTap = null; }
  else { lastTap = {k, i, t: Date.now()}; $('pNote').classList.add('nudge'); clearTimeout(nudgeT); nudgeT = setTimeout(() => $('pNote').classList.remove('nudge'), 1600); return; }
  savePlayer(k); renderPlayer(true);
}
function startPlayer(id, params) {
  const game = DATA.games.find(g => g.id === id) || (DATA.games.length === 1 ? DATA.games[0] : null);
  document.body.classList.add('player'); $('player').hidden = false;
  if (!game) { $('player').innerHTML = '<div class="p-msg"><h2>That game isn’t here</h2><p>Ask the caller for a new link or QR code.</p></div>'; return; }
  $('player').classList.add('has-card');
  load(game); stopAuto();
  document.title = 'Card — ' + G.title + ' ' + G.subtitle;
  const wins = (params.get('win') || 'line').split(',').filter(w => Object.values(WIN_KEYS).includes(w));
  PL = {slots: [], cur: 0, wins: wins.length ? wins : ['line']};
  const names = Object.fromEntries(WINS.map(w => [w.key, w.says]));
  $('pWin').textContent = 'Win with ' + PL.wins.map(w => names[w]).join(' or ');
  $('pHead').checked = store.get('playerHead');
  const ok = n => n >= 1 && n <= G.cards.length;
  const want = parseInt(params.get('card'), 10), saved = store.get(SLOT_KEY[0], G.id), saved2 = store.get(SLOT_KEY[1], G.id);
  const start = ok(want) ? want : ok(saved) ? saved : 0;
  if (start) { PL.slots[0] = slotFor(start); store.set(SLOT_KEY[0], start, G.id); if (ok(saved2) && saved2 !== start) PL.slots[1] = slotFor(saved2); else store.del(SLOT_KEY[1], G.id); }
  renderPlayer(false);
  if (!start) openPicker(0);
  $('pCards').onclick = e => {
    const b = e.target.closest('button[data-i]'); if (!b) return;
    playerTap(+b.closest('.p-card').dataset.slot, +b.dataset.i);
  };
  // the card buttons: with two cards held upright, tap the other card to show it, the shown one to change it
  [$('pCardBtn'), $('pCardBtn2')].forEach((b, k) => { b.onclick = () => {
    if (PL.slots.length > 1 && !sideways() && PL.cur !== k) { PL.cur = k; renderPlayer(false); return; }
    openPicker(k);
  }; });
  $('pPickX').onclick = () => { $('pPick').hidden = true; };
  $('pNums').onclick = e => { const b = e.target.closest('button[data-no]'); if (b && !b.disabled) pickCard(+b.dataset.no, pickSlot); };
  $('pRandom').onclick = () => {
    const free = G.cards.map((_, i) => i + 1).filter(no => !(pickSlot && PL.slots[0] && PL.slots[0].no === no));
    pickCard(free[Math.floor(Math.random() * free.length)], pickSlot);
  };
  $('pMenuBtn').onclick = () => setPMenu($('pMenu').hidden);
  // a tap outside closes the menu and does nothing else (no square gets marked on the way out)
  let swallowT = 0;
  document.addEventListener('pointerdown', e => { if (!$('pMenu').hidden && !e.target.closest('#pMenu, #pMenuBtn')) { setPMenu(false); swallowT = Date.now(); } });
  document.addEventListener('click', e => { if (swallowT && Date.now() - swallowT < 800 && !e.target.closest('#pMenu, #pMenuBtn')) { swallowT = 0; e.stopPropagation(); e.preventDefault(); } }, true);
  document.addEventListener('keydown', e => { if (e.key !== 'Escape') return;
    if (!$('pPick').hidden && PL.slots.length) { $('pPick').hidden = true; e.preventDefault(); }
    else if (!$('pMenu').hidden) { setPMenu(false); $('pMenuBtn').focus(); e.preventDefault(); } });
  $('pFull').onclick = () => { setPMenu(false);
    try { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); else { const r = document.documentElement.requestFullscreen(); if (r && r.catch) r.catch(() => {}); } } catch (err) {} };
  document.addEventListener('fullscreenchange', () => { showPFull(); requestAnimationFrame(fitPlayer); });
  $('pAdd2').onclick = () => openPicker(1);
  $('pDrop2').onclick = () => { setPMenu(false); dropSecond(); };
  $('pHead').onchange = () => { store.set('playerHead', $('pHead').checked); renderPlayer(false); };
  window.addEventListener('resize', () => { fitPlayer(); });
  let armedClear = null;
  $('pClear').onclick = () => {
    if (!armedClear) { $('pClear').classList.add('armed'); armedClear = setTimeout(() => { armedClear = null; $('pClear').classList.remove('armed'); }, 3000); return; }
    clearTimeout(armedClear); armedClear = null; $('pClear').classList.remove('armed');
    PL.slots.forEach((sl, k) => { sl.marks = new Set(); sl.won = false; savePlayer(k); }); setPMenu(false); renderPlayer(false);
  };
  try { document.fonts.ready.then(() => fitPlayer()); } catch (err) {}   // titles can wrap differently in the real fonts
  showPFull(); updateWakeLock();
}

