function renderStage() {
  if ($('stage').hidden) return;
  const last = called[called.length - 1];
  $('sRecent').hidden = !called.length;   // the start screen (QR code) has no recent calls
  $('sT').textContent = G.title; $('sSt').textContent = G.subtitle;
  if (last) {
    const L = letterOf[last];
    $('sNow').innerHTML = '<div class="s-halo" style="--c:' + G.letter_colors[L] + '">' + (T.icons[last] || '').replace('class="ico"', 'class="pop"') + '</div>' +
      '<div class="s-call"><b class="lb" style="background:' + G.letter_colors[L] + '">' + L + '</b><span>' + esc(last) + '</span></div>' +
      ($('showFacts').checked && G.facts && Object.keys(G.facts).length ? '<div class="s-fact"><span>' + esc(factFor(last) || '') + '</span></div>' : '');
  } else {
    // Start screen (first load and after every New Game): the theme and Game Setup on top, then the
    // two ways to play, phones (QR code, taps to Show Big) and paper (this set's PDFs), how to win,
    // and Restore when an older game is waiting. All of it goes at the first call.
    const link = playerLink(), builtIn = !/\(opened\)$/.test(G.label || '');
    const wins = WIN_IDS.filter(id => $(id).checked).map(id => $(id).closest('label').textContent.trim());
    const f = G.files || {}, sheets = Math.ceil(G.cards.length / 2), phones = !!(link && builtIn), paper = builtIn && !!(f.cards || f.legend);
    const sets = DATA.games.filter(g => g.theme === G.theme).length;
    const nm = G.set_name || (/\(opened\)$/.test(G.label || '') ? G.label : '');
    const sub = (sets > 1 && nm ? nm + ' · ' : '') + picsOf(G) + ' pictures · ' + G.cards.length + ' cards';
    const own = T.icons[(DATA.themes[G.theme] || {}).thumb_name] || themeThumb(G.theme);   // drawn like this set
    const pick = '<span class="gth">' + own + '</span><span class="sname"><b>' + esc((DATA.themes[G.theme] || {}).name || G.title) + '</b><small>' + esc(sub) + '</small></span>';
    const ways = (phones ? '<div class="s-way"><div class="s-wt">' + ic('qr') + 'On phones</div>' +
        '<button class="s-qr" id="sQrBig" type="button" aria-label="Show the QR code big" title="Show big">' + QR.svg(link) + '<span class="s-zoom">' + ic('full') + '</span></button>' +
        '<div class="s-wn">Scan for a card</div></div>' : '') +
      (paper ? '<div class="s-way"><div class="s-wt">' + ic('printer') + 'On paper</div><span class="s-pbig">' + ic('printer') + '</span>' +
        (f.cards ? '<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.cards)) + '">' + ic('printer') + '<span>Bingo Cards<i> (PDF)</i></span></a>' : '') +
        (f.legend ? '<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.legend)) + '">' + ic('printer') + '<span>Caller Sheets<i> (PDF)</i></span></a>' : '') +
        '<div class="s-wn">' + G.cards.length + ' cards · ' + sheets + ' sheets</div></div>' : '');
    $('sNow').innerHTML = '<div class="s-start' + (restoreGame ? ' has-restore' : '') + '">' +
      '<div class="s-setup">' + pick +
        '<button class="btn" id="sStartSetup" type="button" title="Game Setup (E)">' + ic('gear') + '<span>' + (DATA.library ? 'Change' : 'Game Setup') + '</span></button></div>' +
      (ways ? (phones && paper ? '<div class="s-how">How are you playing?</div>' : '') + '<div class="s-ways">' + ways + '</div>'
        : '<div class="s-wait">Get ready…</div><div class="s-startl">Cards 1–' + G.cards.length + '</div>') +
      (wins.length ? '<div class="s-startp">Win with <b>' + esc(wins.join(' · ')) + '</b></div>' : '') +
      (restoreGame ? '<div class="s-restore"><span class="rt">Started fresh · last game ' + (restoreGame.at ? esc(new Date(restoreGame.at).toLocaleDateString(undefined, {weekday: 'short', month: 'short', day: 'numeric'})) + ', ' : '') +
        restoreGame.called.length + ' called</span><button class="btn" id="sRestore" type="button">' + ic('undo') + '<span class="r1">Restore</span><span class="rx">Restore Last Game</span></button></div>' : '') + '</div>';
    $('sStartSetup').onclick = () => setInfo(true);
    if ($('sQrBig')) $('sQrBig').onclick = () => showQrBig(true);
  }
  $('sNextL').textContent = called.length ? 'Call Next' : 'Call First Picture';
  $('sNext').setAttribute('aria-label', $('sNextL').textContent + ($('auto').checked ? ', hold to stop Auto-Call' : ', hold for Auto-Call'));
  fitTop(); fitName(); fitFact(); fitHalo();
  // the 4 calls before this one, beside the big picture: tinted with the letter colour, letter in the
  // corner; always 4 slots (empty ones dashed) so nothing moves as the game starts
  const prev = called.slice(-5, -1).reverse();   // the 4 calls before this one, newest first
  $('sRecent').innerHTML = [0, 1, 2, 3].map(i => { const n = prev[i];
    return n ? '<div class="s-pv" style="--c:' + G.letter_colors[letterOf[n]] + '" title="' + letterOf[n] + ' ' + esc(n) + '"><b>' + letterOf[n] + '</b>' + (T.icons[n] || '') + '</div>'
             : '<div class="s-pv empty" aria-hidden="true"></div>'; }).join('');
  $('sNext').disabled = called.length === ALL.length;
  doneBar(called.length === ALL.length);
  placeRecent(); requestAnimationFrame(() => { fitHalo(); placeRecent(); });
  renderStageStatus();
}
// Every picture called: Undo becomes the big green "Hold for Reset" button (the primary one; a tap
// still undoes) and Call Next, which has nothing left to call, shrinks to a quiet white button.
// The two swap the primary look, so each screen size's sizing rules carry over unchanged.
function doneBar(done) {
  const u = $('sUndo'), n = $('sNext');
  document.querySelector('.stage .s-bar').classList.toggle('done', done);
  n.classList.toggle('primary', !done);
  u.classList.toggle('primary', done); u.classList.toggle('iconbtn', !done);
  u.setAttribute('aria-label', done ? 'Hold for Reset (tap to Undo Last Call)' : 'Undo Last Call (hold for New Game)');
  u.title = done ? 'Hold 3 s to Reset · tap to Undo Last Call (Z)' : 'Undo Last Call (Z) · hold 3 s to clear all';
}
