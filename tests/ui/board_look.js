// The Master board marks called and uncalled squares by one rule on every screen, in light and in
// Dark Mode: a called square has a ring in its letter's colour, an uncalled picture is at half
// strength with its colour kept. On the laptop board the latest call's ring is thicker. Small board
// pictures (no names under them) get a heavier outline, and in Dark Mode a called picture gets a
// pale sticker edge, because the drawings' dark outline sinks into a dark tile.
// sizes: 390x844 1600x900
async function test(t) {
  await setup(); $('chime').checked = false;
  await present();
  document.head.insertAdjacentHTML('beforeend', '<style>*,*::before,*::after{transition:none!important;animation:none!important}</style>');
  for (let i = 0; i < 9; i++) $('sNext').click();
  $('sViewBoard').click(); await wait(100);
  const board = document.querySelector('.s-status .s-mb'), named = board.classList.contains('named');
  const tiles = () => [...document.querySelectorAll('.s-status .s-mb .t')];
  const css = (el, p) => getComputedStyle(el)[p];
  const ringOf = el => { const m = /0px 0px 0px (\d+(?:\.\d+)?)px inset/.exec(css(el, 'boxShadow')); return m ? +m[1] : 0; };

  for (const mode of ['light', 'Dark']) {
    if (mode === 'Dark') { $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change')); await wait(60); }
    const on = tiles().filter(e => e.classList.contains('on')), off = tiles().filter(e => !e.classList.contains('on'));
    const last = on.filter(e => e.classList.contains('last')), rest = on.filter(e => !e.classList.contains('last'));
    t.ok(mode + ': 9 called squares, the rest uncalled', on.length === 9 && off.length > 9, on.length + ' / ' + off.length);
    t.ok(mode + ': every called square has a 2px ring', rest.length && rest.every(e => ringOf(e) === 2), rest.map(ringOf).join(' '));
    t.ok(mode + ': uncalled squares have no ring', off.every(e => ringOf(e) === 0), [...new Set(off.map(ringOf))].join(' '));
    t.ok(mode + ': uncalled pictures are at half strength, colour kept',
      off.every(e => css(e.querySelector('svg'), 'opacity') === '0.5' && css(e.querySelector('svg'), 'filter') === 'none'),
      [...new Set(off.map(e => css(e.querySelector('svg'), 'opacity') + ' ' + css(e.querySelector('svg'), 'filter')))].join(' | '));
    t.ok(mode + ': called pictures are at full strength', on.every(e => css(e.querySelector('svg'), 'opacity') === '1'));
    if (named) t.ok(mode + ': the latest call has a thicker ring (4px)', last.length === 1 && ringOf(last[0]) === 4, last.map(ringOf).join(' '));
    const edge = named ? 'stickerEdgeWide' : 'stickerEdge';
    const filters = [...new Set(on.map(e => css(e.querySelector('svg'), 'filter')))].join(' | ');
    if (mode === 'light') t.ok('light: called pictures have no sticker edge', filters === 'none', filters);
    else {
      t.ok('Dark: called pictures have the sticker edge', filters === 'url("#' + edge + '")', filters);
      const flood = document.querySelector('#' + edge + ' feFlood');
      t.ok('Dark: the edge is drawn by a filter in the page, in a pale colour from the colour table',
        !!flood && document.querySelector('#' + edge + ' feMorphology') && css(flood, 'floodColor') === 'rgb(244, 242, 238)', flood && css(flood, 'floodColor'));
    }
  }
  const line = css(document.querySelector('.s-status .s-mb .t svg.ico > g'), 'strokeWidth');
  t.ok(named ? 'pictures with names under them keep the drawn outline (2.5)' : 'small board pictures get the heavier outline (4.2)',
    line === (named ? '2.5px' : '4.2px') || line === (named ? '2.5' : '4.2'), line);
  const box = document.querySelector('.s-status');
  t.ok('the board still fits its panel', box.scrollHeight <= box.clientHeight + 1 && box.scrollWidth <= box.clientWidth + 1, box.scrollWidth + 'x' + box.scrollHeight + ' in ' + box.clientWidth + 'x' + box.clientHeight);
}
