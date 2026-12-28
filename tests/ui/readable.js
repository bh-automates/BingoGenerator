// Text is readable in light and in Dark Mode, in every colour scheme in the library: every piece
// of text on the start screen, each tab, the Controls menu and Game Setup has enough contrast
// with what is behind it (the WCAG AA numbers: 4.5 to 1, or 3 to 1 for large text of 24px, or
// bold 18.66px, and up).
// Not judged, because a machine can't tell what is behind the text: text over a picture or a
// gradient, text drawn inside a picture, and anything under a CSS filter (the Winners tab's card
// numbers in Dark Mode are brightened that way). Disabled controls and single characters (the
// B-I-N-G-O letter badges) are left out too.
// WAITING below lists text drawn in a theme's own colours, which is too pale in most themes
// (white on Standard Bingo's gold Call Next button is 1.8 to 1). How the app should turn a theme
// colour into readable text is the owner's design call (asked 2026-12-28). Until it is made the
// test reports how many of those it saw and judges everything else. Empty the list once fixed.
// sizes: 390x844 1600x900
// budget: 60000
async function test(t) {
  await setup();
  $('chime').checked = false;
  // Colours are judged where they end up: fades run on real time, which the tests skip over.
  document.head.insertAdjacentHTML('beforeend', '<style>*,*::before,*::after{transition:none!important;animation:none!important}</style>');
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', {willReadFrequently: true});
  // any CSS colour (rgb, color-mix results, names) -> [r, g, b, alpha]
  const rgba = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3])).concat(1);
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // the main button and its key hint · the subtitle · Game Setup's links · a winning card's number
  const WAITING = ['.btn.primary', '#sSt', '.about a', '.make a', '.s-wl .card', '.s-cg .win'];
  let judged = 0, waiting = 0;
  function low() {
    const out = [];
    document.querySelectorAll('body *').forEach(el => {
      if (!visible(el) || el.closest('svg') || el.closest('[hidden]') || el.closest('[disabled]')) return;
      if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1)) return;   // has text of its own
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      if (cs.visibility === 'hidden' || r.right < 0 || r.bottom < 0 || r.left > innerWidth || r.top > innerHeight) return;
      const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);    // skip text another layer covers
      if (!top || !(el === top || el.contains(top) || top.contains(el))) return;
      const layers = [];
      for (let p = el; p && p.nodeType === 1; p = p.parentElement) {
        const s = getComputedStyle(p);
        if (s.backgroundImage !== 'none' || s.filter !== 'none' || +s.opacity < 1) return;   // can't be judged (see the top)
        const b = rgba(s.backgroundColor);
        if (b[3] > 0) { layers.push(b); if (b[3] >= 0.99) break; }
      }
      let bg = [255, 255, 255, 1];
      for (let i = layers.length - 1; i >= 0; i--) bg = over(layers[i], bg);
      const size = parseFloat(cs.fontSize), need = size >= 24 || (+cs.fontWeight >= 700 && size >= 18.66) ? 3 : 4.5;
      const got = ratio(over(rgba(cs.color), bg), bg);
      judged++;
      if (got < need && WAITING.some(sel => el.closest(sel))) { waiting++; return; }
      if (got < need) out.push(got.toFixed(2) + ' (needs ' + need + ') ' + (el.id ? '#' + el.id : el.tagName.toLowerCase() + '.' + String(el.className).replace(/ /g, '.')) + ' "' + el.textContent.trim().slice(0, 16) + '"');
    });
    return [...new Set(out)];
  }
  const check = (where) => { const bad = low(); t.ok(where + ': all text is readable', !bad.length, bad.slice(0, 8).join('; ')); };
  // one game per colour scheme in the library (a theme's presets can recolour it)
  const looks = new Map();
  window.__dbg.games.forEach(g => { const k = JSON.stringify([g.colors, g.letter_colors]); if (!looks.has(k)) looks.set(k, g); });
  for (const g of looks.values()) {
    window.__dbg.load(g); await wait(60);
    for (const dark of [false, true]) {
      const mode = g.id.split('/')[0] + (g.preset ? ' ' + g.preset : '') + ', ' + (dark ? 'Dark' : 'light');
      $('sDark').checked = dark; $('sDark').dispatchEvent(new Event('change'));
      $('reset').click(); $('reset').click(); await wait(60);
      check(mode + ', start screen');
      $('sViewWins').click(); await wait(60);
      check(mode + ', Winners tab with no winners');
      for (let i = 0; i < 12; i++) $('sNext').click();
      await wait(60);
      for (const [id, name] of [['sViewBoard', 'Master'], ['sViewCalled', 'Called'], ['sViewCards', 'Cards'], ['sViewWins', 'Winners']]) {
        $(id).click(); await wait(60);
        check(mode + ', ' + name + ' tab');
      }
      $('sCtl').click(); await wait(60);
      check(mode + ', Controls open');
      $('sCtl').click(); await wait(60);
      $('info').hidden = false; await wait(60);
      check(mode + ', Game Setup');
      $('info').hidden = true; await wait(60);
    }
  }
  t.ok('plenty of text was judged', judged > 2000, judged + ' judged; ' + waiting + ' in theme colours are waiting on the design call');
}
