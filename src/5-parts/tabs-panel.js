// Side panel tabs (choices remembered): Master, Called, Cards, Winners.
//   Master  - the master board: names where there's room (click marks by hand), else pictures with a
//             tap tip and a Mark button. Sized to fit.
//   Called  - every call so far, newest first, with its call number.
//   Cards   - every card number; bingos in red with a star. Sized to fit, no scrollbar.
//   Winners - each card's first bingo, in order, ties flagged.
//   Eye       - show / hide the panel.
let sView = store.get('view');
let sShow = store.get('viewShown');
// Biggest square cells that fit n items in a W x H box.
function fitCells(n, W, H, gap) {
  let best = {cols: 1, size: 0};
  for (let cols = 1; cols <= n; cols++) {
    const rows = Math.ceil(n / cols);
    const size = Math.min((W - (cols - 1) * gap) / cols, (H - (rows - 1) * gap) / rows);
    if (size > best.size) best = {cols, size};
  }
  best.size = Math.floor(Math.min(best.size, 72));
  return best;
}
function renderStageStatus() {
  if ($('stage').hidden || !G) return;
  if (sCardNo) showStageCard(sCardNo, true);   // keep an open card up to date as calls come in
  const anyCond = WIN_IDS.some(id => $(id).checked), cs = new Set(called);
  // "# called · # cards have bingo" on one line
  let n = 0;
  if (anyCond) G.cards.forEach(card => { if (evalCard(card, cs).met.length) n++; });
  $('sCountTop').innerHTML = '<span class="pill"><span class="pt">' + called.length + ' / ' + ALL.length + ' called</span><span class="pbar"><span style="width:' + (called.length / ALL.length * 100) + '%"></span></span></span>' +
    (anyCond && $('sShowCount').checked ? '<span class="pill' + (n ? ' red' : '') + '">' + (n ? ic('trophy') + '<span class="pt">' + n + (n === 1 ? ' bingo' : ' bingos') + '</span>' : '<span class="pt">No bingos yet</span>') + '</span>' : '');
  [['sViewCards', 'cards'], ['sViewWins', 'wins'], ['sViewBoard', 'board'], ['sViewCalled', 'called']].forEach(([id, v]) => $(id).setAttribute('aria-pressed', sShow && sView === v));
  $('sEye').setAttribute('aria-pressed', sShow); $('sEye').innerHTML = ic(sShow ? 'eye' : 'eye-off');
  $('sEye').setAttribute('aria-label', sShow ? 'Hide this panel' : 'Show this panel');
  const box = $('sStatus');
  $('stage').classList.toggle('status-on', sShow);
  $('stage').classList.toggle('view-board', sShow && sView === 'board');
  if (!(sShow && sView === 'board')) $('stage').classList.remove('wide-board', 'wider-board');
  box.hidden = !sShow; if (!sShow) return;
  box.classList.toggle('scroll', sView === 'wins' || sView === 'called');
  const W = box.clientWidth, H = box.clientHeight, gap = 5;
  if (sView === 'cards') {
    const cline = anyCond ? '<p class="s-cgc">' + (n ? n + (n === 1 ? ' card has' : ' cards have') + ' bingo <span class="star"></span>' : 'No bingos yet') + ' · tap a card to see its map</p>' : '';
    const f = fitCells(G.cards.length, W, H - (cline ? 28 : 0), gap);
    if (f.size < 22) { f.size = 22; f.cols = Math.max(1, Math.floor((W + gap) / (22 + gap))); box.classList.add('scroll'); }   // tiny screens: readable + scroll
    box.innerHTML = cline + '<div class="s-cg" style="grid-template-columns:repeat(' + f.cols + ',' + f.size + 'px)">' +
      G.cards.map((card, i) => {
        const win = anyCond && evalCard(card, cs).met.length > 0;
        return '<div role="button" tabindex="0" data-no="' + (i + 1) + '" aria-label="Card ' + (i + 1) + '" class="' + (win ? 'win' : '') + '" style="height:' + f.size + 'px;font-size:' + Math.max(11, Math.round(f.size * 0.36)) + 'px">' + (i + 1) + '</div>';
      }).join('') + '</div>' + (anyCond ? '' : '<p class="s-note">No win condition ticked</p>');
  } else if (sView === 'called') {
    box.innerHTML = called.length
      ? '<p class="s-cgc">Newest first · ' + called.length + ' of ' + ALL.length + ' called</p><div class="s-cl">' + called.map((nm, i) => [nm, i]).reverse().map(([nm, i]) =>
          '<span' + (G.labels === false ? ' class="in"' : '') + ' style="--c:' + G.letter_colors[letterOf[nm]] + '" title="' + esc(letterOf[nm] + ' ' + nm) + '"><b>' + letterOf[nm] + '</b>' + (T.icons[nm] || '') +
          (G.labels === false ? '' : esc(nm)) + '<small>#' + (i + 1) + '</small></span>').join('') + '</div>'
      : '<p class="s-note">Nothing called yet</p>';
  } else if (sView === 'board') {
    // Room for names (laptops, TVs): tiles show the picture with its name, and a click marks or
    // unmarks it by hand. Otherwise pictures only; a tap shows the name with a Mark button.
    {
      const k0 = Math.max(...G.letters.map(L => G.columns[L].length)), gw = (W - 16) / 5, th = Math.floor(Math.min((H - 34 - 4 - (k0 - 1) * 4) / k0, 96));
      if (gw >= 88 && th >= 58) {
        $('stage').classList.remove('wide-board', 'wider-board');
        let h = '<div class="s-mb named' + (G.labels === false ? ' nolabels' : '') + '" style="grid-template-columns:repeat(5,minmax(0,1fr));grid-template-rows:34px">' +
          G.letters.map(L => '<div class="h" style="background:' + G.letter_colors[L] + '">' + L + '</div>').join('');
        for (let r = 0; r < k0; r++) G.letters.forEach(L => { const name = G.columns[L][r];
          h += name ? '<div class="t' + (cs.has(name) ? ' on' : '') + (name === called[called.length - 1] ? ' last' : '') + '" role="button" tabindex="0" style="--c:' + G.letter_colors[L] + ';height:' + th + 'px" data-l="' + L + '" data-name="' + esc(name) + '" aria-pressed="' + cs.has(name) + '">' +
            (T.icons[name] || '') + (G.labels === false ? '' : '<span class="nm">' + esc(name) + '</span>') + '</div>' : '<div style="height:' + th + 'px"></div>'; });
        box.innerHTML = h + '</div>';
        return;
      }
    }
    // Letters across the top (like the master sheet), or down the side when that gives bigger
    // pictures - e.g. a phone on its side, where height is scarce.
    const k = Math.max(...G.letters.map(L => G.columns[L].length)), g2 = 4, half = Math.ceil(k / 2), split = 14;
    // Three layouts; whichever gives the biggest pictures wins:
    //   across - B I N G O over the columns (like the master sheet)
    //   down   - letters down the left side (short, wide screens)
    //   halves - two "across" boards side by side, rows split between them (many pictures per letter)
    // `m` keeps a few px spare: real phones lose some to rounding, safe areas and borders.
    const m = 4;
    const across = Math.floor(Math.min((W - 4 * g2 - m) / 5, (H - k * g2 - m) / (k + 0.7), 72));
    const down = Math.floor(Math.min((W - k * g2 - m) / (k + 0.7), (H - 4 * g2 - m) / 5, 72));
    const halves = k >= 8 ? Math.floor(Math.min((W - 8 * g2 - split - m) / 10, (H - half * g2 - m) / (half + 0.7), 72)) : 0;
    // Near ties go to halves (two compact boards): a long sideways row only wins when its pictures
    // are clearly bigger, so a pixel either way doesn't flip the layout between window sizes.
    const best = Math.max(across, down);
    let size = halves && halves >= best - 2 ? halves : best;
    let mode = size === halves && halves >= best - 2 ? 'halves' : size === across ? 'across' : 'down';
    // Small pictures on a landscape screen: give the board half the width and draw again at
    // the new size. Window resizes start the choice over.
    if (size < 34 && !$('stage').classList.contains('wide-board') && matchMedia('(orientation:landscape)').matches) { $('stage').classList.add('wide-board'); return renderStageStatus(); }
    // Still too small (a short phone on its side, browser and system bars showing): give the board
    // more of the width before falling back to scrolling.
    if (size < 16 && $('stage').classList.contains('wide-board') && !$('stage').classList.contains('wider-board')) { $('stage').classList.add('wider-board'); return renderStageStatus(); }
    if (size < 16) { size = 16; box.classList.add('scroll'); }   // tiny screens: readable + scroll
    let head = Math.round(size * 0.7);
    const tile = (L, r) => { const name = G.columns[L][r];
      return name ? '<div class="t' + (cs.has(name) ? ' on' : '') + '" style="--c:' + G.letter_colors[L] + ';height:' + size + 'px" title="' + esc(L + ' ' + name) + '" data-l="' + L + '" data-name="' + esc(name) + '">' + (T.icons[name] || '') + '</div>' : '<div style="height:' + size + 'px"></div>'; };
    const hdr = L => '<div class="h" style="background:' + G.letter_colors[L] + ';font-size:' + Math.round(head * 0.72) + 'px' + (mode === 'down' ? ';height:' + size + 'px' : '') + '">' + L + '</div>';
    const acrossBoard = (r0, r1) => {
      let h = '<div class="s-mb" style="grid-template-columns:repeat(5,' + size + 'px);grid-template-rows:' + head + 'px">' + G.letters.map(hdr).join('');
      for (let r = r0; r < r1; r++) G.letters.forEach(L => { h += tile(L, r); });
      return h + '</div>';
    };
    const draw = () => {
    head = Math.round(size * 0.7);
    let html;
    if (mode === 'down') {
      html = '<div class="s-mb" style="grid-template-columns:' + head + 'px repeat(' + k + ',' + size + 'px)">';
      G.letters.forEach(L => { html += hdr(L); for (let r = 0; r < k; r++) html += tile(L, r); });
      html += '</div>';
    } else if (mode === 'halves') {
      html = '<div class="s-mb2" style="gap:' + split + 'px">' + acrossBoard(0, half) + acrossBoard(half, k) + '</div>';
    } else html = acrossBoard(0, k);
    box.innerHTML = html;
    };
    draw();
    // Safety net: if the board still spills over on a real device, redraw before it's painted -
    // as halves when the sideways row didn't fit, otherwise a size smaller.
    // (the last tile's edge is checked too: a grid's fixed tracks can stick out of its own box)
    const spills = () => { const b = box.getBoundingClientRect(), ts = box.querySelectorAll('.t'), l = ts.length ? ts[ts.length - 1].getBoundingClientRect() : b;
      return box.scrollWidth > box.clientWidth || box.scrollHeight > box.clientHeight || l.right > b.right + 0.5 || l.bottom > b.bottom + 0.5; };
    for (let tries = 0; tries < 6 && !box.classList.contains('scroll') && spills(); tries++) {
      if (mode === 'down' && halves >= 16) { mode = 'halves'; size = halves; }
      else if (size > 16) size--;
      else break;
      draw();
    }
  } else {
    const log = anyCond ? winLog() : [], per = {};
    log.forEach(w => per[w.call] = (per[w.call] || 0) + 1);
    box.innerHTML = log.length
      ? '<ol class="s-wl">' + log.map(w => '<li data-no="' + w.no + '" role="button" tabindex="0"><span class="callno">Call #' + w.call + '</span><span class="card">Card ' + w.no + '</span><span>' +
          esc(w.met.join(' + ')) + '</span>' + (per[w.call] > 1 ? '<span class="tie">tie</span>' : '') + '</li>').join('') + '</ol>'
      : '<p class="s-note">' + (anyCond ? 'No winners yet' : 'No win condition ticked') + '</p>';
  }
}
