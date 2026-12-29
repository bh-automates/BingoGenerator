// Open game file: works on every caller page. A game.json carries its own pictures,
// so sets from any theme (or anyone) can be loaded.
$('openWrap').hidden = false;
$('openBtn').onclick = () => $('file').click();
// A file that can't be used says why under the button and leaves Game Setup open to try another.
function fileError(msg) { $('fileErr').textContent = msg; $('fileErr').hidden = !msg; if (msg) $('file').value = ''; }
$('file').onchange = async () => {
  const f = $('file').files[0]; if (!f) return;
  fileError('');   // clear an old message now, not after the read
  let text = null;
  try { text = await f.text(); } catch (e) {}
  openGameText(text, f.name);
  $('file').value = '';
};
// Add an opened game.json to the page and load it (the test copy calls this directly).
function openGameText(text, fname) {
  fileError('');
  try {
    const g = JSON.parse(text);
    if (!g.columns || !g.cards || !g.letters) throw new Error('not a game.json');
    if (g.assets) {                         // pictures travel inside game.json
      const th = DATA.themes[g.theme] || (DATA.themes[g.theme] = {name: g.assets.name, art: {}});
      const a = th.art[artKey(g)] || (th.art[artKey(g)] = {icons: {}, scenes: {}});
      Object.assign(a.icons, g.assets.icons || {});
      (g.assets.scene_names || []).forEach((n, i) => { if (g.assets.scenes && g.assets.scenes[i] && !a.scenes[n]) a.scenes[n] = g.assets.scenes[i]; });
      g.scenes = g.assets.scene_names || g.scenes || [];
      delete g.assets;
      if (![...$('themeSel').options].some(o => o.value === g.theme))
        $('themeSel').insertAdjacentHTML('beforeend', '<option value="' + esc(g.theme) + '">' + esc(th.name) + '</option>');
    }
    const art = themeArt(g);
    if (!DATA.themes[g.theme] || g.letters.some(L => (g.columns[L] || []).some(n => !art.icons[n]))) {
      fileError('That file is missing some pictures. Rebuild it with the latest generator, or open its own caller.html.'); return;
    }
    g.id = g.id || (g.theme + '/' + fname); g.label = (g.label || fname) + ' (opened)';
    if (!DATA.library) { DATA.library = true; $('fixed').hidden = true; $('pick').hidden = false;
      const slugs = [...new Set(DATA.games.map(x => x.theme).concat(g.theme))];
      $('themeSel').innerHTML = slugs.map(s => '<option value="' + esc(s) + '">' + esc(DATA.themes[s].name) + '</option>').join('');
      $('themeSel').onchange = () => pickTheme($('themeSel').value);
      $('setSel').onchange = () => load(DATA.games.find(x => x.id === $('setSel').value)); }
    DATA.games.push(g); $('themeSel').value = g.theme; fillSets(g.theme, g.id); setInfo(false);
  } catch (e) { fileError('Couldn’t read that file. Choose a game.json from a saved set.'); }
}


