// One card's bingo map and verdict (the card pop-up).
function cardView(no) {
  const card = G.cards[no - 1];
  if (!card) return {mini: '', verdict: 'Card #' + (no || '?') + " isn't in this set (1–" + G.cards.length + ').', color: ''};
  const {hit, met, winCells} = evalCard(card);
  const noNames = G.labels === false;   // names off (e.g. numbers): the picture is enough
  let html = '<div class="mini' + (noNames ? ' nolabels' : '') + '">' + G.letters.map(L => '<div class="lh" style="background:' + G.letter_colors[L] + '">' + L + '</div>').join('');
  card.forEach((n, i) => {
    const cls = (winCells.has(i) ? 'win' : hit[i] ? 'hit' : '') + (n === null ? ' free' : '');
    html += '<div class="' + cls + '" style="--c:' + G.letter_colors[G.letters[i % G.letters.length]] + '">' + (n === null ? esc(G.free_top) : (T.icons[n] || '') + (noNames ? '' : '<span>' + esc(n) + '</span>')) + '</div>';
  });
  html += '</div>';
  const marked = hit.filter(Boolean).length;
  if (!WIN_IDS.some(id => $(id).checked)) return {mini: html, verdict: 'Pick at least one pattern in Game Settings → Win With.', color: ''};
  return {mini: html, color: met.length ? G.colors.frame_outer : '',
          verdict: met.length ? ic('check-circle') + '<span>BINGO! Card #' + no + ' has ' + esc(met.join(' + ')) + '.</span>'
                              : '<span>No bingo yet — ' + marked + ' of 25 squares marked.</span>'};
}

