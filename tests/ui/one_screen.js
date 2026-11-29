// sizes: 390x844 844x390 1440x900
// One screen for every device: Master (names where there's room, click to mark; otherwise pictures
// with a tap tip and a Mark button), Called (newest first), Cards (count line), 4 recent-call slots
// that never move, no "Called" note, Full Screen and Game Setup buttons, Dark Mode everywhere.
async function test(t) {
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
  t.ok('Full Screen and Game Setup buttons', visible($('sFull')) && visible($('sSetup')) && $('sFull').getAttribute('aria-label') === 'Full Screen');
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
  // Dark Mode covers Controls and Game Setup
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change'));
  $('sCtl').click(); await wait(30);
  t.ok('Controls dark in Dark Mode', getComputedStyle($('sDrawer')).backgroundColor === 'rgb(27, 28, 33)');
  $('sSetup').click(); await wait(30);
  t.ok('Game Setup dark in Dark Mode', getComputedStyle($('info')).backgroundColor === 'rgb(17, 18, 22)');
  $('infoX').click(); $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
}
