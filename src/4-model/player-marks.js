function savePlayer(k) {
  const sl = PL.slots[k]; if (!sl) return;
  sl.at = Date.now(); store.set('marks', {marks: [...sl.marks], at: sl.at}, pKey(sl.no)); store.set(SLOT_KEY[k], sl.no, G.id);
}
// Marks with no change for STALE_MS (or saved before marks carried a time) are from an earlier game.
function playerMarks(no) {
  const v = store.get('marks', pKey(no));
  return v && !Array.isArray(v) && Array.isArray(v.marks) && !isOld(v.at) ? {marks: v.marks, at: v.at} : {marks: [], at: 0};
}
function playerFreshIfOld() {
  let any = false;
  PL.slots.forEach((sl, k) => { if (sl.marks.size && isOld(sl.at)) { sl.marks = new Set(); sl.won = false; savePlayer(k); any = true; } });
  return any;
}
function slotFor(no) { const pm = playerMarks(no); return {no, marks: new Set(pm.marks), at: pm.at, won: false}; }
function pickCard(no, k = 0) {
  if (k && (!PL.slots.length || PL.slots[0].no === no)) k = 0;
  if (!k && PL.slots[1] && PL.slots[1].no === no) { dropSecond(true); }   // card 2 picked as card 1: just one card
  PL.slots[k] = slotFor(no); store.set(SLOT_KEY[k], no, G.id);
  if (k) PL.cur = 1;
  $('pPick').hidden = true; renderPlayer(false);
}
function dropSecond(quiet) {
  PL.slots.length = Math.min(PL.slots.length, 1); PL.cur = 0; store.del(SLOT_KEY[1], G.id);
  if (!quiet) renderPlayer(false);
}
