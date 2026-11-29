// Game Setup: all three panels (Game Setup, Make Your Own Set, About These Games) use one type
// scale: panel titles, section headers, subheaders and body text match across panels.
// sizes: 390x844 1600x900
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
  $('info').hidden = true;
}
