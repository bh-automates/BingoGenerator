const PARAMS = new URLSearchParams(location.search);
if (PARAMS.has('play')) startPlayer(PARAMS.get('play'), PARAMS);
else {
if (DATA.library) {
  $('pick').hidden = false;
  const slugs = Object.keys(DATA.themes).filter(s => DATA.games.some(g => g.theme === s));
  $('themeSel').innerHTML = slugs.map(s => '<option value="' + esc(s) + '">' + esc(DATA.themes[s].name) + '</option>').join('');
  $('themeSel').onchange = () => pickTheme($('themeSel').value);
  $('setSel').onchange = () => load(DATA.games.find(g => g.id === $('setSel').value));
  // Which game opens: a link's ?theme=slug or slug/preset (then taken off the address, so a reload
  // keeps what the caller picks next), else the set last used here, else this month's featured game
  // (library/featured.json), else the first set.
  const want = PARAMS.get('theme'), lastId = store.get('last'), F = DATA.featured || {};
  const month = String(new Date().getMonth() + 1);
  const start = (want && linkGame(want)) || DATA.games.find(g => g.id === lastId) ||
    DATA.games.find(g => g.id === ((F.by_month || {})[month] || F.otherwise)) || DATA.games[0];
  if (PARAMS.has('theme')) { const u = new URL(location.href); u.searchParams.delete('theme'); try { history.replaceState(null, '', u.href); } catch (e) {} }
  autoPick = !(want && linkGame(want)) && start.id !== lastId;   // this month's game: not remembered yet
  $('themeSel').value = start.theme; fillSets(start.theme, start.id);
  autoPick = false;
} else {
  $('fixed').hidden = false;
  load(DATA.games[0]);
}
openStage();   // one screen for every device; Full Screen is a button, not a separate mode
}
