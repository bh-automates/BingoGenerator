// Tap a card number (Cards) or a winner (Winners) to pop up that card's bingo map.
var sCardNo = 0;
let bingoPaused = false;
let bingoTie = [];
function showBingoMoment(nos) {
  bingoTie = nos.slice(1);
  $('sCard').classList.add('bingo'); showStageCard(nos[0], true);
  if ($('auto').checked && !paused) { bingoPaused = true; setPaused(true); }
  $('sCard').querySelector('.s-card-in').scrollTop = 0;
  $('sCardBack').focus({preventScroll: true});
}
function showStageCard(no, keepFocus) {
  if (!keepFocus) $('sCard').classList.remove('bingo');
  sCardNo = no; const v = cardView(no);
  const w = $('sCard').classList.contains('bingo') && winLog().find(x => x.no === no);
  $('sCardT').textContent = 'Card #' + no + (w ? ' · ' + w.met.join(' + ') : '') +
    (w && bingoTie.length ? ' · tie with ' + (bingoTie.length === 1 ? 'Card ' : 'Cards ') + bingoTie.join(', ') : ''); $('sCardMini').innerHTML = v.mini;
  $('sCardV').innerHTML = v.verdict; $('sCardV').style.color = v.color; $('sCard').hidden = false; if (!keepFocus) $('sCardX').focus();
}
function hideStageCard() {
  sCardNo = 0; $('sCard').hidden = true; $('sCard').classList.remove('bingo');
  if (bingoPaused) { bingoPaused = false; if (paused) setPaused(false); }
}
$('sStatus').addEventListener('click', e => {
  const t = e.target.closest('[data-no]'); if (t) { showStageCard(+t.dataset.no); return; }
  const p = e.target.closest('.t[data-name]'); if (!p) return;
  if (p.closest('.named')) toggleCall(p.dataset.name); else showTip(p);
});
// Called board: tap a picture to see its letter and name for a moment.
let tipTimer = null;
function showTip(el) {
  const r = el.getBoundingClientRect(), tip = $('sTip');
  const on = called.includes(el.dataset.name); tip.dataset.name = el.dataset.name;
  tip.innerHTML = '<b style="color:color-mix(in srgb,' + G.letter_colors[el.dataset.l] + ' 55%, white)">' + el.dataset.l + '</b>' + esc(el.dataset.name) +
    '<button type="button" class="tipmark">' + ic('check') + (on ? 'Unmark' : 'Mark') + '</button>';
  tip.hidden = false;
  const half = tip.offsetWidth / 2 + 6, x = Math.min(Math.max(r.left + r.width / 2, half), innerWidth - half);
  tip.style.left = x + 'px'; tip.style.top = Math.max(r.top, tip.offsetHeight + 12) + 'px';
  clearTimeout(tipTimer); tipTimer = setTimeout(() => { tip.hidden = true; }, 4000);
}
$('sTip').addEventListener('click', e => { if (e.target.closest('.tipmark')) { const n = $('sTip').dataset.name; $('sTip').hidden = true; if (letterOf[n]) toggleCall(n); } });
window.addEventListener('resize', () => { $('sTip').hidden = true; if ($('stage').classList.contains('wide-board')) { $('stage').classList.remove('wide-board', 'wider-board'); renderStageStatus(); } });
$('sStatus').addEventListener('keydown', e => { const m = e.target.closest('.named .t[data-name]'); if (m && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); toggleCall(m.dataset.name); return; }
  const t = e.target.closest('[data-no]'); if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); showStageCard(+t.dataset.no); } });
$('sCardX').onclick = $('sCardBack').onclick = () => { hideStageCard(); if (!$('stage').hidden) $('sNext').focus(); };
$('sCard').onclick = e => { if (e.target === $('sCard')) hideStageCard(); };   // tap outside the card
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('sCard').hidden) { e.stopImmediatePropagation(); e.preventDefault(); hideStageCard(); } }, true);
