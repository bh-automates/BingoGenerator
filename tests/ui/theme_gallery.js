// Game Setup's theme gallery and set box: one tile per theme; the chosen theme's sets show as a
// single line (one set), style cards (one length each) or style rows of picture-count chips
// (Standard Bingo). Choosing loads the set, keeps focus, and each theme remembers its last set.
// The start screen names the set.
// sizes: 390x844 1600x900 844x390
// budget: 15000
async function test(t) {
  await setup();
  setInfo(true, true); await wait(150);
  const tiles = () => [...$('gal').querySelectorAll('.gtile')];
  const tile = s => $('gal').querySelector('[data-theme="' + s + '"]');
  t.ok('one tile per theme, each with a picture and a set count', tiles().length === $('themeSel').options.length &&
    tiles().every(b => b.querySelector('.gth svg') && /\d+ sets?$/.test(b.lastChild.textContent)), tiles().length);
  t.ok('the current theme is pressed', tiles().filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.theme).join() === __dbg.G.theme);
  const over = tiles().filter(b => b.scrollWidth > b.clientWidth + 1);
  t.ok('tile names fit', !over.length, over.map(b => b.textContent).join(' | '));

  const go = async s => { tile(s).click(); await wait(250); };
  // one set: a single line, nothing to pick
  await go('bridal-shower');
  t.ok('a one-set theme loads and shows a single "only set" line', __dbg.G.theme === 'bridal-shower' && !!$('setBox').querySelector('.gone') &&
    /the only set/.test($('setBox').textContent) && !$('setBox').querySelector('[data-set]'));
  t.ok('the tile keeps keyboard focus after loading', document.activeElement === tile('bridal-shower'));
  // styles with one length each: cards
  await go('baby-shower');
  const cards = [...$('setBox').querySelectorAll('.gcard')];
  t.ok('Baby Shower shows one card per style with its name, note and pictures', cards.length === 3 &&
    cards.map(c => c.querySelector('b').textContent).sort().join() === 'Boy,Girl,Surprise' && cards.every(c => /\d+ pictures/.test(c.textContent) && c.querySelector('small')));
  const girl = cards.find(c => /Girl/.test(c.textContent));
  girl.click(); await wait(250);
  t.ok('a style card loads that set', /girl/.test(__dbg.G.id) && $('setBox').querySelector('[aria-pressed="true"]').dataset.set === __dbg.G.id);
  t.ok('the hidden Version list follows', $('setSel').value === __dbg.G.id);
  // many sets: style rows with picture-count chips
  await go('standard-bingo');
  const rows = [...$('setBox').querySelectorAll('.gsrow')], chips = [...$('setBox').querySelectorAll('.gchip')];
  t.ok('Standard Bingo shows a row per style and a chip per set', rows.length === 4 && chips.length === 9, rows.length + ' rows, ' + chips.length + ' chips');
  t.ok('chips read pictures and Quick / Medium / Full', chips.every(c => /^\d+(Quick|Medium|Full)$/.test(c.textContent)) &&
    chips.some(c => /Quick/.test(c.textContent)) && chips.some(c => /Full/.test(c.textContent)));
  const fifty = chips.find(c => /^50/.test(c.textContent));
  fifty.click(); await wait(250);
  t.ok('a chip loads that set (Classic, 50 pictures)', /classic-10-per-letter/.test(__dbg.G.id), __dbg.G.id);
  const pressed = getComputedStyle($('setBox').querySelector('.gchip[aria-pressed="true"]'));
  t.ok('the pressed chip keeps dark, readable text', pressed.color !== 'rgb(255, 255, 255)', pressed.color + ' on ' + pressed.backgroundColor);
  t.ok('the chip keeps focus and is pressed', document.activeElement && document.activeElement.dataset.set === __dbg.G.id && document.activeElement.getAttribute('aria-pressed') === 'true');
  // each theme remembers its set
  await go('baby-shower');
  t.ok('back to Baby Shower: the set last used there (Girl)', /girl/.test(__dbg.G.id), __dbg.G.id);
  await go('standard-bingo');
  t.ok('back to Standard Bingo: Classic 50 again', /classic-10-per-letter/.test(__dbg.G.id), __dbg.G.id);
  // fits inside the Game Setup panel
  const panel = $('pick').closest('.panel').getBoundingClientRect();
  const out = [...$('pick').querySelectorAll('.gtile, .gchip, .gcard, .gsrow')].filter(el => { const r = el.getBoundingClientRect(); return r.left < panel.left - 1 || r.right > panel.right + 1; });
  t.ok('everything stays inside the Game Setup panel', !out.length, out.length);
  // an opened game.json of the same style and size shows up tagged, with its own label
  const g0 = __dbg.G, copy = Object.assign({}, g0, {id: 'standard-bingo/mine', label: 'mine',
    assets: {name: 'Standard Bingo', icons: __dbg.T.icons, scenes: [], scene_names: []}});
  __dbg.open(JSON.stringify(copy), 'mine.json'); await wait(200); setInfo(true, true); await wait(150);
  const mine = $('setBox').querySelector('[data-set="standard-bingo/mine"]');
  t.ok('an opened file gets its own chip, tagged Opened, with a label that tells it apart', !!mine && /Opened/.test(mine.textContent) &&
    new Set([...$('setBox').querySelectorAll('.gchip')].map(c => c.getAttribute('aria-label'))).size === $('setBox').querySelectorAll('.gchip').length, mine && mine.getAttribute('aria-label'));
  [...$('setBox').querySelectorAll('.gchip')].find(c => /^50/.test(c.textContent) && !/Opened/.test(c.textContent)).click(); await wait(250);
  // the start screen names the set
  setInfo(false, true); await wait(100);
  const sub = document.querySelector('.s-setup .sname small').textContent;
  t.ok('the start screen names the style and size', /^Classic · 50 pictures · \d+ cards$/.test(sub), sub);
  // Dark Mode
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change')); setInfo(true, true); await wait(150);
  t.ok('Dark Mode: tiles are dark', getComputedStyle(tile('christmas')).backgroundColor === 'rgb(27, 28, 33)', getComputedStyle(tile('christmas')).backgroundColor);
}
