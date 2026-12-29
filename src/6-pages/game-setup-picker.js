// library picker: Theme -> Saved set, plus loading any game.json
// Switching theme comes back to the set last used in that theme, not its first one, so a caller who
// printed (say) Baby Girl and looks at another theme doesn't land on Baby Boy.
// ?theme=slug or slug/preset: that theme's set last used here if it fits, else its biggest one.
function linkGame(want) {
  want = String(want).toLowerCase();
  const exact = DATA.games.find(g => g.id.toLowerCase() === want); if (exact) return exact;   // a whole set id
  const [slug, preset] = want.split('/');
  let cand = DATA.games.filter(g => g.theme === slug && (!preset || g.preset === preset));
  if (!cand.length) cand = DATA.games.filter(g => g.theme === slug);   // a style that isn't there: still that theme
  if (!cand.length) return null;
  const last = cand.find(g => g.id === store.get('themeSet', slug));
  return last || cand.reduce((a, b) => picsOf(b) > picsOf(a) || (picsOf(b) === picsOf(a) && b.cards.length > a.cards.length) ? b : a);
}
function gameLink() {   // this page, opening on this exact set (just the theme when it has only one)
  const one = DATA.games.filter(g => g.theme === G.theme).length === 1;
  return playerBase() + '?theme=' + (one ? G.theme : G.id).split('/').map(encodeURIComponent).join('/');
}
function pickTheme(slug) { fillSets(slug, store.get('themeSet', slug)); }
// The gallery and set box in Game Setup mirror #themeSel / #setSel (hidden), which stay the one
// source of truth. A theme with one set shows a single line; styles with one length each show as
// cards; otherwise each style is a row of picture-count chips (Standard Bingo).
const picsOf = g => g.letters.reduce((n, L) => n + g.columns[L].length, 0);
const lenWord = n => n / 5 <= 8 ? 'Quick' : n / 5 <= 12 ? 'Medium' : 'Full';
function themeThumb(slug) {
  const th = DATA.themes[slug] || {};
  if (th.thumb) return th.thumb;
  const a = Object.values(th.art || {})[0];
  return a ? Object.values(a.icons)[0] || '' : '';
}
function renderPick() {
  if (!DATA.library || !G) return;
  $('gameLinkRow').hidden = false;
  const slugs = [...$('themeSel').options].map(o => o.value);
  $('gal').innerHTML = slugs.map(s => { const n = DATA.games.filter(g => g.theme === s).length;
    return '<button type="button" class="gtile" data-theme="' + esc(s) + '" aria-pressed="' + (s === G.theme) + '"><span class="gth">' + themeThumb(s) +
      '</span><b>' + esc((DATA.themes[s] || {}).name || s) + '</b><span>' + n + (n === 1 ? ' set' : ' sets') + '</span></button>'; }).join('');
  const games = DATA.games.filter(g => g.theme === G.theme);
  const opened = g => /\(opened\)$/.test(g.label || '');
  const thName = (DATA.themes[G.theme] || {}).name || G.title;
  const styleOf = g => g.set_name || (opened(g) ? g.label.replace(/\s*\(opened\)$/, '') : thName);
  const tag = g => opened(g) ? '<span class="gtag">Opened</span>' : '';
  const groups = new Map();
  games.forEach(g => { const k = styleOf(g); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(g); });
  groups.forEach(v => v.sort((a, b) => picsOf(a) - picsOf(b)));
  let h = '';
  if (games.length === 1) h = '<div class="gone"><span class="ok">' + ic('check') + '</span><span><b>' + esc((DATA.themes[G.theme] || {}).name || G.title) + '</b><small>' +
    picsOf(G) + ' pictures · ' + G.cards.length + ' cards · the only set</small></span></div>';
  else if ([...groups.values()].every(v => v.length === 1)) h = '<div class="gcards">' + games.map(g => '<button type="button" class="gcard" data-set="' + esc(g.id) + '" aria-pressed="' + (g.id === G.id) + '"><b>' +
    esc(styleOf(g)) + tag(g) + '</b>' + (g.set_note ? '<small>' + esc(g.set_note) + '</small>' : '') + '<i>' + picsOf(g) + ' pictures</i></button>').join('') + '</div>';
  else {
    groups.forEach((v, k) => { h += '<div class="gsrow"><div class="gsn"><b>' + esc(k) + '</b>' + (v[0].set_note ? '<small>' + esc(v[0].set_note) + '</small>' : '') + '</div><div class="gchips">' +
      v.map(g => { const twin = v.some(x => x !== g && picsOf(x) === picsOf(g));   // same size twice: say what differs
        const small = opened(g) ? 'Opened' : twin ? g.cards.length + ' cards' : lenWord(picsOf(g));
        return '<button type="button" class="gchip" data-set="' + esc(g.id) + '" aria-pressed="' + (g.id === G.id) + '" aria-label="' +
          esc(k + ', ' + picsOf(g) + ' pictures' + (twin || opened(g) ? ', ' + small : '')) + '"><b>' + picsOf(g) + '</b><small>' + small + '</small></button>'; }).join('') + '</div></div>'; });
    h += '<p class="note">Pictures = how many get called: more pictures, a longer game.</p>';
  }
  $('setBox').innerHTML = h;
}
$('gal').onclick = e => {
  const b = e.target.closest('[data-theme]'); if (!b) return;
  const s = b.dataset.theme;
  if (s !== G.theme) { $('themeSel').value = s; pickTheme(s); }
  const nb = $('gal').querySelector('[data-theme="' + CSS.escape(s) + '"]'); if (nb) nb.focus();   // the tile was redrawn
};
$('setBox').onclick = e => {
  const b = e.target.closest('[data-set]'); if (!b) return;
  const id = b.dataset.set;
  if (id !== G.id) { $('setSel').value = id; load(DATA.games.find(g => g.id === id)); }
  const nb = $('setBox').querySelector('[data-set="' + CSS.escape(id) + '"]'); if (nb) nb.focus();
};
function fillSets(themeSlug, pickId) {
  const games = DATA.games.filter(g => g.theme === themeSlug);
  $('setSel').innerHTML = games.map(g => '<option value="' + esc(g.id) + '">' + esc(g.label) + ' · ' + g.cards.length + ' cards</option>').join('');
  const g = games.find(x => x.id === pickId) || games[0];
  $('setSel').value = g.id; load(g);
}
