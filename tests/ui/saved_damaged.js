// Damaged saved data never stops the page. Every setting this browser remembers is read through
// the SAVED table in the page (src/3-tables/saved.js), which checks its kind: a bad value reads as the
// setting's default. Here every saved setting holds something of the wrong kind before the page
// starts, and a saved game of each wrong shape is opened.
// before: localStorage.clear(); [['wins', 'null'], ['collapsed', 'null'], ['voice3', '"loud"'], ['voice2', '5'], ['voice', 'null'], ['stageView', '"zzz"'], ['stageShow', 'null'], ['stageDark', '"yes"'], ['stageShowCount', '[1]'], ['bingoPop', 'null'], ['chime', '7'], ['facts', '{}'], ['last', '{"a":1}'], ['themeSet:christmas', '5'], ['themeSet:standard-bingo', 'null']].forEach(([k, v]) => localStorage.setItem('bingo-caller:' + k, v));
// sizes: 1300x757
async function test(t) {
  await setup();
  const G = window.__dbg.G;
  t.ok('a game loads', !!G && boardNames().length > 0, G && G.id);
  t.ok('Win With falls back to Line only', $('winLine').checked && !$('winX').checked && !$('winAll').checked);
  t.ok('the tabs fall back to Master, showing', $('sViewBoard').getAttribute('aria-pressed') === 'true', $('sViewBoard').getAttribute('aria-pressed'));
  t.ok('Dark Mode falls back to off', !$('sDark').checked && !$('stage').classList.contains('dark'));
  t.ok('the other switches fall back to their defaults', $('chime').checked && $('showFacts').checked && !$('sBingoPop').checked && $('sShowCount').checked);
  t.ok('Game Settings sections are open', !$('callBody').hidden && !$('gameBody').hidden);
  t.ok('the voice falls back to Device Default at normal speed', $('voiceSel').value === '' && +$('rate').value === 0.9, $('voiceSel').value + ' / ' + $('rate').value);
  $('sNext').click(); await wait(50);
  t.ok('Next still calls', count() === 1, count());
  t.ok('and the call is saved as a good record', Array.isArray(JSON.parse(localStorage.getItem('bingo-caller:' + G.id + ':' + boardNames().length + ':' + G.cards.length)).called));

  // a saved game of the wrong shape opens as a new game
  const KEY = 'bingo-caller:' + G.id + ':' + boardNames().length + ':' + G.cards.length;
  for (const [label, bad] of [['null', 'null'], ['a number', '42'], ['text', '"hello"'], ['calls that are a number', '{"called":7}'],
                              ['calls that are text', '{"called":"abc"}'], ['a time that is text', '{"called":[],"at":"noon"}'], ['not JSON at all', '{oops']]) {
    localStorage.setItem(KEY, bad); localStorage.setItem(KEY + ':prev', bad);
    let err = '';
    try { window.__dbg.load(G); } catch (e) { err = e.message; }
    t.ok('a saved game that is ' + label + ' opens as a new game', !err && count() === 0, err || count());
  }
  // good saved data, old and new, still loads (the check must not throw away real games)
  const three = boardNames().slice(0, 3);
  localStorage.removeItem(KEY + ':prev');
  localStorage.setItem(KEY, JSON.stringify({called: three, scene: 1, round: 2, at: Date.now()}));
  window.__dbg.load(G);
  t.ok('a good saved game loads', count() === 3, count());
  localStorage.setItem(KEY, JSON.stringify(three.slice(0, 2)));
  window.__dbg.load(G);
  const aside = JSON.parse(localStorage.getItem(KEY + ':prev') || 'null');   // no time saved = an earlier party: set aside for Restore
  t.ok('the oldest format (a bare list of calls) is still read', count() === 0 && !!aside && aside.called.length === 2, JSON.stringify(aside));
}
