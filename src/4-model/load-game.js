function load(game) {
  stopAuto();
  G = game; T = themeArt(G);
  const r = document.documentElement.style;
  r.setProperty('--outer', G.colors.frame_outer); r.setProperty('--inner', G.colors.frame_inner);
  r.setProperty('--title', G.colors.title_color); r.setProperty('--subtitle', G.colors.subtitle_color);
  const band = (hexRgb(G.colors.frame_inner) || WHITE).map(v => Math.round(v * 0.09 + 255 * 0.91));   // the header's pale band: 9% of the inner colour
  r.setProperty('--inner-deep', deepen(G.colors.frame_inner, WHITE)); r.setProperty('--outer-deep', deepen(G.colors.frame_outer, WHITE));
  r.setProperty('--outer-ink', deepen(G.colors.frame_outer, CHIP)); r.setProperty('--subtitle-ink', deepen(G.colors.subtitle_color, band));
  $('themeVal').textContent = T.name; $('setVal').textContent = G.label;
  $('cmdEx').innerHTML = ('python3 generate.py build --theme ' + G.theme + ' --cards 40 --card-seed 7 --save-as my-set').split(' ').map(w => '<span>' + esc(w) + '</span>').join(' ');
  $('pathEx').textContent = 'library/' + G.theme + '/generations/my-set/';
  letterOf = {}; G.letters.forEach(L => G.columns[L].forEach(n => letterOf[n] = L));
  ALL = Object.keys(letterOf);
  const saved = store.get('game', KEY());
  called = (Array.isArray(saved) ? saved : (saved.called || [])).filter(n => letterOf[n]);
  sceneIx = saved.scene || 0; factRound = saved.round || 0; savedAt = saved.at || 0;
  const prev = store.get('gamePrev', KEY() + ':prev');
  restoreGame = called.length < KEEP_PREV && prev && Array.isArray(prev.called) && prev.called.length ? prev : null;
  freshIfOld();
  showScene();
  if (typeof renderPlayerQr === 'function') renderPlayerQr();
  $('factsLine').hidden = !(G.facts && Object.keys(G.facts).length);   // only for themes that have facts
  prevWinners = new Set();
  if (!autoPick) {   // remember the choice (this month's automatic game waits for a choice or a call)
    store.set('last', G.id);
    if (G.theme) store.set('themeSet', G.id, G.theme);
  }
  renderPick();
  showPrint();
  render(false);
}

