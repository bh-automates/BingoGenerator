// Game Setup: all three panels (Game Setup, Make Your Own Set, About These Games) use one type
// scale: panel titles, section headers, subheaders and body text match across panels.
// sizes: 390x701 1600x757
async function test(t) {
  await setup();
  $('info').hidden = false; document.querySelectorAll('#info details').forEach(d => d.open = true); await wait(50);
  const css = el => { const c = getComputedStyle(el); return c.fontSize + ' ' + c.fontWeight + ' ' + c.color; };
  const same = (sel, label) => { const v = [...document.querySelectorAll(sel)].filter(visible).map(css); t.ok(label + ' match (' + v.length + ')', v.length > 1 && new Set(v).size === 1, [...new Set(v)].join(' | ')); };
  same('#info .panel > h2:first-child', 'panel titles');
  same('#info .panel > h2:not(:first-child), #info #openWrap h2, #info summary .st', 'section headers');
  same('#info h3', 'subheaders');
  same('#info .note:not(ol):not(ul), #info .note li, #info .src', 'body text');
  const panels = [...document.querySelectorAll('#info .panel')];
  t.ok('every panel has body text in the same style', panels.every(p => [...p.querySelectorAll('.note')].some(n => css(n) === css(document.querySelector('#info .print .note')))));
  t.ok('folds show their arrow on the right', [...document.querySelectorAll('#info summary')].every(s => getComputedStyle(s, '::after').content !== 'none'));
  const cmd = $('cmdEx');
  t.ok('the terminal command wraps between words, not off the edge', cmd.scrollWidth <= cmd.clientWidth + 1 && cmd.querySelectorAll('span').length >= 10);
  t.ok('print buttons are not link-colored', getComputedStyle(document.querySelector('#printBtns a.btn')).color !== getComputedStyle($('skillZip')).color);
  t.ok('tips are a list', document.querySelectorAll('#info .tips li').length === 5);
  // a file that can't be used says why under Open Game File, and Game Setup stays open
  // The real file input once; a File read can lose the race with the test browser's fast-forwarded
  // clock, so give it time. The rest goes straight to the same code (__dbg.open) without the race.
  const pick = async (text, name, msg) => { const dt = new DataTransfer(); dt.items.add(new File([text], name)); $('file').files = dt.files;
    $('file').dispatchEvent(new Event('change')); for (let i = 0; i < 60 && !msg.test($('fileErr').textContent); i++) await wait(100); };
  $('openWrap').hidden = false;
  await pick('{not json', 'broken.json', /Couldn.t read/);
  t.ok('a broken file says so and Game Setup stays open', !$('info').hidden && visible($('fileErr')) && /Couldn.t read that file/.test($('fileErr').textContent), $('fileErr').textContent);
  __dbg.open(JSON.stringify({theme: 'nope', letters: ['B'], columns: {B: ['Ghost']}, cards: [[]]}), 'other.json'); await wait(50);
  t.ok('a file with missing pictures says so', !$('info').hidden && /missing some pictures/.test($('fileErr').textContent), $('fileErr').textContent);
  t.ok('the message is in the warning red at body size', getComputedStyle($('fileErr')).color === 'rgb(176, 13, 39)' && getComputedStyle($('fileErr')).fontSize === '13px');
  key('Escape'); await wait(30); key('e'); await wait(30);
  t.ok('closing Game Setup clears the message', !$('info').hidden && $('fileErr').hidden);
  $('info').hidden = true;
}
