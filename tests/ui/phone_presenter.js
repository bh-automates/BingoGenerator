// sizes: 390x844 360x740 844x390 820x1180 1600x900
// Phone presenter polish: title on one line, no scenes on phones, the last 5 calls as lettered picture
// chips down the right of the big picture in portrait, Controls as a full-height left half on a phone on its side, New Game stays in presenter mode
// and closes Controls, the header × closes Controls before exiting.
async function test(t) {
  await setup(); $('chime').checked = false;
  await present();
  for (let i = 0; i < 7; i++) $('sNext').click();
  await wait(100);
  const phone = innerWidth <= 600 || innerHeight <= 520;
  const h1 = $('sT').getBoundingClientRect(), st = $('sSt').getBoundingClientRect();
  t.ok('title on one line', st.top >= h1.top - 2 && st.bottom <= h1.bottom + 2, h1.top + '-' + h1.bottom + ' / ' + st.top + '-' + st.bottom);
  t.ok('title clear of the buttons', overlaps(['sT', 'sCtl']) === 0 && overlaps(['sSt', 'sCtl']) === 0);
  t.ok('top bar title on one line', $('t').closest('h1').getBoundingClientRect().height < 34);
  const sc = $('sTop').querySelector('.scene');
  t.ok(phone ? 'no header scene on phones' : 'header scene on big screens', phone ? !sc || !visible(sc) : !!sc && visible(sc));
  if (innerWidth <= 600 && innerHeight > innerWidth) {
    const rc = [...$('sRecent').children], halo = $('sNow').querySelector('.s-halo').getBoundingClientRect();
    t.ok('up to 5 recent calls beside the picture', rc.length === 5 && rc.every(visible), rc.length);
    t.ok('recent calls run down the right side', new Set(rc.map(c => Math.round(c.getBoundingClientRect().left))).size === 1 &&
      rc[0].getBoundingClientRect().left > innerWidth / 2 && rc.every((c, i) => !i || c.getBoundingClientRect().top > rc[i - 1].getBoundingClientRect().top));
    t.ok('recent calls clear of the big picture', rc.every(c => c.getBoundingClientRect().left >= halo.right - 2), Math.round(halo.right) + ' / ' + Math.round(rc[0].getBoundingClientRect().left));
    t.ok('recent calls show their letter', rc.every(c => /^[A-Z]$/.test(c.querySelector('b').textContent)));
    t.ok('recent calls in view', rc.every(inView));
    t.ok('tabs stay clear of the bottom bar', $('sViewCards').getBoundingClientRect().bottom <= document.querySelector('.s-bar').getBoundingClientRect().top);
  }
  $('sCtl').click(); await wait(100);
  if (innerHeight <= 520) {
    const d = $('sDrawer').getBoundingClientRect();
    t.ok('Controls fill the left half', d.left <= 1 && Math.abs(d.width - innerWidth / 2) < 4 && d.bottom >= innerHeight - 1, JSON.stringify(d));
  }
  // New Game from the drawer (two taps) keeps presenter mode
  $('reset').click(); $('reset').click(); await wait(100);
  t.ok('New Game stays in presenter mode', !$('stage').hidden && count() === 0);
  t.ok('New Game closes Controls, back to the calling screen', $('sDrawer').hidden);
  $('sCtl').click(); await wait(50); $('sExit').click(); await wait(50);
  t.ok('header × closes Controls first', $('sDrawer').hidden && !$('stage').hidden);
  $('sDrawerX').click(); $('sNext').click(); key('q'); await wait(50); $('clearAskGo').click(); await wait(100);
  t.ok('Clear Boards stays in presenter mode', !$('stage').hidden && count() === 0);
}
