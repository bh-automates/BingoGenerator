// sizes: 390x844 844x390 1440x900
// One screen for every device: Master (names where there's room, click to mark; otherwise pictures
// with a tap tip and a Mark button), Called (newest first), Cards (count line), 4 recent-call slots
// that never move, no "Called" note, Full Screen and Game Setup buttons, Dark Mode everywhere.
async function test(t) {
  const called = () => [...document.querySelectorAll('#board .tile')].filter(x => x.getAttribute('aria-pressed') === 'true').map(x => x.querySelector('.n').textContent);
  await setup(); $('chime').checked = false;
  const slot = () => { const b = $('sRecent').children[0].getBoundingClientRect(); return Math.round(b.left) + ',' + Math.round(b.top) + ',' + Math.round(b.width); };
  t.ok('no recent column on the start screen', !visible($('sRecent')));
  $('sNext').click(); await wait(50);
  t.ok('4 empty recent slots after the first call', $('sRecent').children.length === 4 && [...$('sRecent').children].every(c => c.classList.contains('empty')));
  const s0 = slot();
  $('sNext').click(); await wait(50);
  const s2 = slot();
  for (let i = 0; i < 4; i++) $('sNext').click(); await wait(50);
  t.ok('recent slots never move', s0 === slot() && s2 === slot(), s0 + ' / ' + s2 + ' / ' + slot());
  t.ok('no "Called" note pops up', !$('snack').classList.contains('show'));
  t.ok('top bar: no Game Setup button, Full Screen stays', !document.querySelector('.s-tools #sSetup') && visible($('sFull')) && $('sFull').getAttribute('aria-label') === 'Full Screen');
  $('sCtl').click(); await wait(30);
  const gs = $('sSetup').getBoundingClientRect(), dr = $('sDrawer').getBoundingClientRect();
  // Game Setup: the gear under the close button (always in sight) and the last button in Game Settings
  const gg = $('sSetupG').getBoundingClientRect();
  t.ok('Game Setup gear in sight in Controls, and Game Setup ends Game Settings', inView($('sSetupG')) && gg.top >= dr.top && gg.bottom <= dr.bottom &&
       $('dGame').lastElementChild.contains($('sSetup')), [gg.top, gg.bottom, dr.top, dr.bottom].map(Math.round).join());
  $('sSetup').click(); await wait(30);
  t.ok('it opens Game Setup and closes Controls', !$('info').hidden && $('sDrawer').hidden);
  $('infoX').click(); await wait(30);
  t.ok('closing Game Setup puts focus on Controls', $('info').hidden && document.activeElement === $('sCtl'));
  // Master
  $('sViewBoard').click(); await wait(80);
  const named = !!$('sStatus').querySelector('.named');
  const wide = innerWidth >= 1200 && innerHeight >= 700;
  t.ok(wide ? 'Master shows names on a big screen' : 'Master shows pictures only on a phone', named === wide);
  const free = window.__dbg.G.letters.map(L => window.__dbg.G.columns[L]).flat().find(n => !window.__dbg.G && false || !document.querySelector('#sStatus .t.on[data-name="' + n + '"]'));
  const before = count();
  const tile = () => $('sStatus').querySelector('.t[data-name="' + free + '"]');
  tile().click(); await wait(50);
  if (named) t.ok('click marks a picture by hand', count() === before + 1 && tile().classList.contains('on'));
  else {
    t.ok('tap shows the name with a Mark button', !$('sTip').hidden && $('sTip').textContent.includes(free) && /Mark/.test($('sTip').querySelector('.tipmark').textContent));
    $('sTip').querySelector('.tipmark').click(); await wait(50);
    t.ok('Mark marks it', count() === before + 1 && $('sTip').hidden);
  }
  // Called
  $('sViewCalled').click(); await wait(50);
  const first = $('sStatus').querySelector('.s-cl span');
  t.ok('Called lists newest first', first && first.textContent.includes(free) && /#\d+/.test(first.textContent));
  // Cards
  $('sViewCards').click(); await wait(50);
  t.ok('Cards has the bingo count line', /bingo/i.test($('sStatus').querySelector('.s-cgc').textContent));
  t.ok('tab names fit', [...document.querySelectorAll('.s-seg button')].every(b => b.scrollWidth <= b.clientWidth + 1));
  // long names shrink to one line
  const longest = window.__dbg.G.letters.map(L => window.__dbg.G.columns[L]).flat().sort((x, y) => y.length - x.length)[0];
  $('sViewBoard').click(); await wait(30);
  for (let i = 0; i < 3 && called().slice(-1)[0] !== longest; i++) { if (!called().includes(longest)) $('sStatus').querySelector('.t[data-name="' + longest + '"]').click(); else { $('sNext').click(); } await wait(30); }
  const call = $('sNow').querySelector('.s-call');
  t.ok('a long name fits on one line', call && call.scrollWidth <= call.clientWidth + 1 && call.querySelector('span').getBoundingClientRect().height < parseFloat(getComputedStyle(call).fontSize) * 1.6, longest);
  // nothing is called behind Game Setup; Esc closes only the top layer
  $('sTip').hidden = true;   // a picture tip from the Master tab would be the top layer for Esc
  $('sSetup').click(); await wait(30);
  const n0 = count(); key(' '); key('n'); key('z'); key('q'); await wait(30);
  t.ok('no shortcuts behind Game Setup', count() === n0 && $('clearAsk').hidden && !$('info').hidden);
  key('?'); await wait(30); key('Escape'); await wait(30);
  t.ok('Esc closes the shortcuts list but not Game Setup', $('help').hidden && !$('info').hidden);
  key('Escape'); await wait(30);
  t.ok('Esc closes Game Setup and returns focus to Controls', $('info').hidden && document.activeElement === $('sCtl'), $('info').hidden + ' ' + (document.activeElement.id || document.activeElement.tagName));
  $('sCtl').click(); document.dispatchEvent(new Event('fullscreenchange')); await wait(30);
  t.ok('leaving full screen closes an open pop-up', $('sDrawer').hidden);
  // New Game never asks for full screen by itself
  let asked = false; const rf = $('stage').requestFullscreen; $('stage').requestFullscreen = () => { asked = true; return Promise.resolve(); };
  key('q'); await wait(20); key('q'); await wait(50);
  t.ok('New Game does not go full screen', !asked && count() === 0);
  $('stage').requestFullscreen = rf;
  // the controls still work like the checkboxes behind them (from the old look test)
  t.ok('no sideways scroll', document.documentElement.scrollWidth <= innerWidth + 1);
  const kh = $('sNext').querySelector('.kh');
  t.ok('key hints only with a keyboard', innerWidth > 600 ? true : !visible(kh));
  $('sCtl').click(); await wait(30);
  const before2 = $('winX').checked; $('winX').closest('.ptile').click(); await wait(20);
  t.ok('pattern tile toggles its checkbox', $('winX').checked !== before2);
  $('winX').closest('.ptile').click();
  $('secsChip').click(); await wait(20); $('qsecs').querySelector('[data-s="10"]').click(); await wait(20);
  t.ok('timing picker sets seconds', $('secs').value === '10' && /10s/.test($('secsChip').textContent));
  $('secsChip').click(); $('sDrawerX').click();
  $('sNext').click(); $('sViewBoard').click(); await wait(30);
  const on = $('sStatus').querySelector('.t.on');
  t.ok('called pictures get the faint check', on && getComputedStyle(on, '::after').opacity !== '1' && getComputedStyle(on, '::after').content !== 'none');
  // Dark Mode covers Controls and Game Setup
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change'));
  $('sCtl').click(); await wait(30);
  t.ok('Controls dark in Dark Mode', getComputedStyle($('sDrawer')).backgroundColor === 'rgb(27, 28, 33)');
  t.ok('the Game Setup button and gear in Controls are dark too', ['sSetup', 'sSetupG', 'sDrawerX'].every(id => getComputedStyle($(id)).backgroundColor === 'rgb(36, 37, 43)'),
       ['sSetup', 'sSetupG', 'sDrawerX'].map(id => getComputedStyle($(id)).backgroundColor).join(' '));
  $('sSetup').click(); await wait(30);
  t.ok('Game Setup dark in Dark Mode', getComputedStyle($('info')).backgroundColor === 'rgb(17, 18, 22)');
  $('infoX').click(); $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
}
