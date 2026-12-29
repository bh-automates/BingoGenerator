function cardHtml(sl, ev) {
  const no = sl.no, card = G.cards[no - 1], k = G.letters.length;
  const sc = T.scenes.length ? T.scenes[(no - 1) % T.scenes.length] : '';
  const c = G.colors, f = G.fonts || {};
  let h = '<div class="pc' + (sc ? ' scened' : '') + (G.labels === false ? ' nolabels' : '') + '" style="--fo:' + c.frame_outer + ';--fi:' + c.frame_inner + '">' +
    (sc ? sc.replace('<svg', '<svg class="scene" preserveAspectRatio="xMidYMid slice"') : '');
  if (G.header !== false) h += '<div class="pc-top" style="font-family:\'' + esc(f.title || 'Lora') + '\',Lora,Georgia,serif"><div class="pc-ttl" style="color:' + c.title_color + '">' + esc(G.title) + '</div><div class="pc-ttl2" style="color:' + c.subtitle_color + '">' + esc(G.subtitle) + '</div></div>';
  else if (sc) h += '<div class="pc-top"></div>';
  h += '<div class="pc-letters">' + G.letters.map(L => '<div class="pc-lt" style="color:' + G.letter_colors[L] + ';border-color:' + G.letter_colors[L] + '">' + L + '</div>').join('') + '</div><div class="pc-grid">';
  card.forEach((n, i) => {
    const L = G.letters[i % k], win = ev.winCells.has(i) ? ' win' : '';
    if (n === null) h += '<div class="pc-cell pc-free' + win + '"><div class="fr" style="color:' + (c.free_top_color || c.frame_inner) + '">' + esc(G.free_top) + '</div>' +
      '<div class="fs" style="color:' + (c.free_bottom_color || c.frame_outer) + ';font-family:\'' + esc(f.free_bottom || 'Lora') + '\',\'Lora\',cursive;font-style:italic">' + esc(G.free_bottom) + '</div></div>';
    else h += '<button type="button" class="pc-cell' + (sl.marks.has(i) ? ' on' : '') + win + '" data-i="' + i + '" style="--c:' + G.letter_colors[L] + '" aria-pressed="' + sl.marks.has(i) + '" aria-label="' + esc(L + ' ' + n) + '">' +
      (T.icons[n] || '') + (G.labels === false ? '' : '<span class="pc-nm">' + esc(n) + '</span>') + '</button>';
  });
  return h + '</div><div class="pc-foot">Card #' + no + '</div></div>';
}
function renderPlayer(fresh) {
  const S = PL.slots, two = S.length > 1;
  if (PL.cur >= S.length) PL.cur = 0;
  $('player').classList.toggle('two', two); $('player').dataset.cur = PL.cur;
  $('player').classList.toggle('nohead', !$('pHead').checked);
  $('pCardBtn2').hidden = !two;
  $('pAdd2').hidden = !S.length || two; $('pDrop2').hidden = !two;
  if (two) $('pDrop2L').textContent = 'Remove Card #' + S[1].no;
  if (!S.length) { $('pCard').innerHTML = $('pCard2').innerHTML = ''; $('pBingo').hidden = true; $('pCardBtn').textContent = 'Choose a Card'; return; }
  const evs = S.map(sl => playerEval(G.cards[sl.no - 1], sl.marks, PL.wins));
  $('pCard').innerHTML = cardHtml(S[0], evs[0]);
  $('pCard2').innerHTML = two ? cardHtml(S[1], evs[1]) : '';
  [$('pCardBtn'), $('pCardBtn2')].forEach((b, k) => { if (!S[k]) return;
    b.innerHTML = '<span class="cl">Card&nbsp;</span>#' + S[k].no + ' ▾'; b.classList.toggle('cur', two && PL.cur === k);
    b.setAttribute('aria-label', 'Card #' + S[k].no + (two ? (PL.cur === k ? ', shown, tap to change' : ', tap to show') : ', tap to change')); });
  const won = S.map((sl, k) => [sl, evs[k]]).filter(([, ev]) => ev.met.length);
  $('pBingo').hidden = !won.length;
  if (won.length) $('pBingo').innerHTML = 'BINGO! ' + (two ? 'Card #' + won.map(([sl]) => sl.no).join(' and #') : 'You have ' + esc(won[0][1].met.join(' + '))) +
    '<small>Show card #' + won.map(([sl]) => sl.no).join(' and #') + ' to the caller</small>';
  if (fresh && won.some(([sl]) => !sl.won)) { try { navigator.vibrate && navigator.vibrate([120, 60, 120]); } catch (e) {} }
  S.forEach((sl, k) => { sl.won = evs[k].met.length > 0; });
  fitPlayer();
}
// Sideways: the cards fill the height (no scrolling), side by side. A card's sizes are in cqw, so its
// height grows with its width: measure once at a set width, then scale. Upright, the width decides.
function fitPlayer() {
  const box = $('pCards'), cards = [$('pCard'), $('pCard2')].filter(c => c.firstChild && c.offsetParent);
  [$('pCard'), $('pCard2')].forEach(c => { c.style.width = ''; });
  if (!sideways() || !cards.length) return;
  const n = cards.length, gap = parseFloat(getComputedStyle(box).columnGap) || 0;
  const W = (box.clientWidth - gap * (n - 1)) / n, H = box.clientHeight;
  cards.forEach(c => { c.style.width = '300px'; });
  const h = Math.max(...cards.map(c => c.offsetHeight));
  let w = Math.floor(Math.min(W, 300 * H / h));
  cards.forEach(c => { c.style.width = w + 'px'; });
  const h2 = Math.max(...cards.map(c => c.offsetHeight));
  if (h2 > H) { w = Math.floor(w * H / h2) - 1; cards.forEach(c => { c.style.width = w + 'px'; }); }
}
