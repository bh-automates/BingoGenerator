// The pictures and header scenes for one game, in that game's art style (finish, plus the drawing
// style for themes drawn several ways). Must match art_key() in caller.py.
function artKey(g) { return (g.style ? g.style + '/' : '') + (g.finish || 'color'); }
// Pictures with ids inside (clip paths) get fresh ids every time they're read: the page holds many
// copies of one picture, and url(#id) resolves to the first, which may sit in a hidden element.
let uidSeq = 0;
function uniqueIds(svg) {
  if (typeof svg !== 'string' || svg.indexOf(' id="') < 0) return svg;
  const u = '-u' + (++uidSeq);
  return svg.replace(/ id="([^"]+)"/g, ' id="$1' + u + '"').replace(/url\(#([^)]+)\)/g, 'url(#$1' + u + ')').replace(/href="#([^"]+)"/g, 'href="#$1' + u + '"');
}
function themeArt(g) {
  const th = DATA.themes[g.theme] || {}, a = (th.art || {})[artKey(g)] || {icons: {}, scenes: {}};
  const icons = new Proxy(a.icons, {get: (o, k) => uniqueIds(o[k])});
  return {name: th.name, icons: icons, scenes: (g.scenes || []).map(n => a.scenes[n]).filter(Boolean)};
}
