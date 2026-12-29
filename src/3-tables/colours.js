// Letter colour for SMALL text: a touch darker so it stays readable (e.g. the gold N).
const tc = L => 'color-mix(in srgb,' + G.letter_colors[L] + ' 78%, black)';
// Readable theme colours. A theme's colours are chosen for its printed cards, and some are too pale
// for text on a screen (white on Standard Bingo's gold was 1.8 to 1). deepen() leaves a colour
// alone when it already reads, and otherwise mixes in just enough black, 2% at a time, to reach
// TEXT_MIN against the colour it meets. load() turns the results into the CSS tokens
// --inner-deep and --outer-deep (under white text, or as text on white), --outer-ink (text on a
// chip) and --subtitle-ink (the subtitle on the header's pale band). Dark Mode has its own rules.
const TEXT_MIN = 4.5;                                     // contrast for normal text (WCAG AA)
const WHITE = [255, 255, 255], CHIP = [241, 239, 234];    // CHIP: the pale chips text sits on (--chip)
const hexRgb = h => /^#[0-9a-f]{6}$/i.test(h || '') ? [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)) : null;
const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
const contrast = (a, b) => (Math.max(lum(a), lum(b)) + 0.05) / (Math.min(lum(a), lum(b)) + 0.05);
function deepen(hex, meets) {
  const c = hexRgb(hex);
  if (!c) return hex;                                     // not #RRGGBB: left as it is
  let p = 100, m = c;
  while (p > 0 && contrast(m, meets) < TEXT_MIN) { p -= 2; m = c.map(v => Math.round(v * p / 100)); }
  return p === 100 ? hex : 'rgb(' + m.join(',') + ')';
}
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

