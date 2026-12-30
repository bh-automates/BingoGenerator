// Presenter mode: a full-screen view for a TV or projector (F toggles, Esc exits).
// Each picture has several fun facts; every round (New game) shows the next one.
function factFor(name) {
  const f = G && G.facts && G.facts[name]; if (!f) return '';
  const list = Array.isArray(f) ? f : [f];
  return list[factRound % list.length];
}
// Fun fact: a fixed two-line box under the name, so the picture never changes size. A long fact
// shrinks until it fits two lines; a short one sits centered in the box.
// The picture name stays on one line: a long name ("Star of Bethlehem" on a phone) shrinks to fit.
function fitName() {
  const el = $('sNow').querySelector('.s-call'); if (!el) return;
  el.style.fontSize = ''; el.style.height = '';
  el.style.height = el.offsetHeight + 'px';   // keep the full-size line height when the text shrinks
  let fs = parseFloat(getComputedStyle(el).fontSize);
  while (el.scrollWidth > el.clientWidth + 1 && fs > 16) { fs -= 1; el.style.fontSize = fs + 'px'; }
}
// Phone on its side: the title, subtitle and pills share one row beside the buttons. When they don't
// fit (a small phone, a long title), the title and subtitle shrink together. It fits against the widest
// pills the game can show ("40 / 40 called", the bingo pill), so the title never changes size mid-game.
function fitTop() {
  const w = document.querySelector('.stage .s-top .words'), h = document.querySelector('.stage .s-top h1'), sp = document.querySelector('.stage .s-top .ttl span');
  if (!w || !h) return;
  h.style.fontSize = ''; if (sp) sp.style.fontSize = '';
  if (!SHORT_LAND.matches) return;
  const tools = document.querySelector('.stage .s-tools');   // the row stops where the buttons start
  if (tools) $('stage').style.setProperty('--toolsw', tools.offsetWidth + 'px');   // on the stage: the top bar's words and the phone bingo banner both read it
  const pills = $('sCountTop'), was = pills.innerHTML;
  if (G) pills.innerHTML = '<span class="pill"><span class="pt">' + ALL.length + ' / ' + ALL.length + ' called</span></span><span class="pill red">' + ic('trophy') + '<span class="pt">' + G.cards.length + ' bingos</span></span>';
  const room = () => (tools ? tools.getBoundingClientRect().left : w.getBoundingClientRect().right) - 8;
  const end = () => Math.max(...[...w.querySelectorAll('.ttl > *, .s-hcount > *')].map(e => e.getBoundingClientRect().right));
  let f = parseFloat(getComputedStyle(h).fontSize); const r = sp ? parseFloat(getComputedStyle(sp).fontSize) / f : 0;
  while (end() > room() && f > 14) { f -= 1; h.style.fontSize = f + 'px'; if (sp) sp.style.fontSize = (f * r).toFixed(1) + 'px'; }
  pills.innerHTML = was;
}
function fitFact() {
  const box = $('sNow').querySelector('.s-fact'), sp = box && box.firstChild; if (!sp) return;
  sp.style.fontSize = '';
  let fs = parseFloat(getComputedStyle(sp).fontSize);
  while (sp.offsetHeight > box.clientHeight + 1 && fs > 9) { fs -= 0.5; sp.style.fontSize = fs + 'px'; }
}
// The picture takes the height the name and the fun-fact box leave. On a short screen (a phone on
// its side with the browser bar showing) it shrinks, so the name and fact never run into Call Next.
// Its size depends only on the screen (the name and fact boxes are fixed heights), so it doesn't
// change from call to call.
function fitHalo() {
  const now = $('sNow'), halo = now.querySelector('.s-halo'); if (!halo) return;
  halo.style.width = halo.style.height = '';
  const cs = getComputedStyle(now);
  const room = now.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
  let rest = 0;
  for (const el of now.children) if (el !== halo) { const m = getComputedStyle(el); rest += el.offsetHeight + parseFloat(m.marginTop) + parseFloat(m.marginBottom); }
  const fit = Math.floor(room - rest), r = $('sRecent');
  r.style.removeProperty('--pv'); r.dataset.fitpv = '';
  if (fit < halo.offsetHeight) {
    const size = Math.max(60, fit);
    halo.style.width = halo.style.height = size + 'px';
    // the recent-calls column beside it shrinks to match, so it stays centred on the picture
    if (matchMedia('(orientation:landscape)').matches) {
      const gap = parseFloat(getComputedStyle(r).rowGap) || 0, pv = Math.floor((size - 3 * gap) / 4);
      if (r.firstElementChild && r.firstElementChild.offsetHeight > pv) { r.style.setProperty('--pv', pv + 'px'); r.dataset.fitpv = pv; }
    }
  }
}
// Landscape: the recent-calls column is centred on the big picture's circle (the picture sits above
// the name and fact, so it isn't the middle of its row).
// Panel hidden: the eye lines up under the last top-bar button (Full Screen, or Controls where full
// screen isn't possible), right edges matching and the same size, a small gap below the header line.
function placeEye() {
  const side = document.querySelector('#stage .s-side'), eye = $('sEye');
  side.style.top = side.style.right = ''; eye.style.width = eye.style.height = '';
  if (sShow) return;
  const anchor = [$('sFull'), $('sCtl')].find(b => b.offsetWidth), st = $('stage').getBoundingClientRect();
  if (!anchor) return;
  const a = anchor.getBoundingClientRect(), small = innerWidth <= 600 || innerHeight <= 520;
  side.style.right = Math.round(st.right - a.right) + 'px';
  side.style.top = Math.round($('sTop').getBoundingClientRect().bottom - st.top + (small ? 10 : 16)) + 'px';
  eye.style.width = eye.style.height = Math.round(Math.min(a.height, 48)) + 'px';
}
function placeRecent() {
  placeEye();
  const r = $('sRecent'), halo = $('sNow').querySelector('.s-halo'), land = matchMedia('(orientation:landscape)').matches;
  r.style.marginTop = r.style.marginLeft = '';
  const call0 = $('sNow').querySelector('.s-call');
  if (call0 && call0.style.maxWidth) { call0.style.maxWidth = ''; fitName(); }
  if (!halo || !r.offsetHeight || !land) return;
  // tabs panel hidden in landscape: the call is centred, so the column sits just right of the picture
  if (land && !sShow) { const h0 = halo.getBoundingClientRect(), b0 = r.getBoundingClientRect(); r.style.marginLeft = Math.max(0, h0.right + 14 - b0.left) + 'px'; }
  if (innerHeight <= 520 && sizeRecentTall(r, halo)) return;
  const h = halo.getBoundingClientRect(), b = r.getBoundingClientRect();
  r.style.marginTop = Math.max(0, h.top + h.height / 2 - b.top - b.height / 2) + 'px';
}
// Short landscape (a phone on its side): the recent-calls column may run from the top of the picture
// down to the bottom of the called name instead of staying centred on the picture, so each chip's
// picture can be at least twice its letter badge. Its size depends only on the screen (the picture's
// size), never on the called name, so the chips don't move from call to call; instead the name line is
// kept clear of the column (a long name shrinks, as fitName() does anyway). Returns false (keep the
// centred column) when the picture alone already gives chips that size.
function sizeRecentTall(r, halo) {
  const call = $('sNow').querySelector('.s-call'), first = r.firstElementChild; if (!call || !first) return false;
  if (r.dataset.fitpv) r.style.setProperty('--pv', r.dataset.fitpv + 'px'); else r.style.removeProperty('--pv');   // start from fitHalo's size
  const gap = parseFloat(getComputedStyle(r).rowGap) || 0, badge = first.querySelector('b'), bw = badge ? badge.offsetWidth : 14;
  const need = Math.ceil(2 * bw / 0.74);                    // chip size whose picture (74%) is 2x the badge
  if (first.offsetHeight >= need) return false;
  const h = halo.getBoundingClientRect(), c = call.getBoundingClientRect(), b = r.getBoundingClientRect();
  const span = c.bottom - h.top;
  const side = b.right - h.right - 8;                      // room right of the picture
  const pv = Math.floor(Math.min(64, (span - 3 * gap) / 4, side));
  if (pv <= first.offsetHeight) return false;
  r.style.setProperty('--pv', pv + 'px');
  const b2 = r.getBoundingClientRect();
  r.style.marginTop = Math.max(0, h.top - b2.top) + 'px';   // top of the column level with the picture's top
  // keep the name (centred under the picture) clear of the column: a long name shrinks instead
  const cx = h.left + h.width / 2, maxw = Math.floor(2 * (b2.left - 8 - cx));
  if (maxw > 0 && c.width > maxw) { call.style.maxWidth = maxw + 'px'; fitName(); }
  else if (maxw > 0) call.style.maxWidth = maxw + 'px';
  return true;
}
window.addEventListener('resize', () => { if (!$('stage').hidden) { fitTop(); fitName(); fitFact(); fitHalo(); placeRecent(); } });
// Fonts and the first layout settle after start-up: size everything again once they have.
const resettle = () => { if (!$('stage').hidden && G) renderStage(); };
window.addEventListener('load', resettle);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(resettle);
