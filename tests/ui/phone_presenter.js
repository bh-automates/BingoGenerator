// sizes: 390x844 360x740 844x390 820x1180 1600x900
// Phone presenter polish: title on one line, no scenes on phones, the last 5 calls as lettered picture
// chips down the right of the big picture (left of the tabs panel in landscape), Controls as a full-height left half on a phone on its side, New Game stays in presenter mode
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
  {
    const rc = [...$('sRecent').children], halo = $('sNow').querySelector('.s-halo').getBoundingClientRect(), side = document.querySelector('.s-side').getBoundingClientRect();
    t.ok('4 recent calls beside the picture', rc.length === 4 && rc.every(visible) && rc.every(inView), rc.length);
    t.ok('recent calls clear of the picture', rc.every(c => c.getBoundingClientRect().left >= halo.right - 2));
    if (innerWidth > innerHeight) {
      t.ok('recent calls left of the tabs panel', rc.every(c => c.getBoundingClientRect().right <= side.left + 1), Math.round(rc[0].getBoundingClientRect().right) + ' / ' + Math.round(side.left));
      const mid = (rc[0].getBoundingClientRect().top + rc[3].getBoundingClientRect().bottom) / 2;
      // (headless windows lose ~130px of height to browser UI; when the picture overflows its row there, skip)
      // short landscape may instead run the column from the picture's top to the name's bottom
      const callB = document.querySelector('#sNow .s-call').getBoundingClientRect().bottom, top0 = rc[0].getBoundingClientRect().top;
      const tall = innerHeight <= 520 && Math.abs(top0 - halo.top) < 3 && rc[3].getBoundingClientRect().bottom <= callB + 2;
      if (halo.top >= $('sNow').getBoundingClientRect().top) t.ok('recent calls centred on the picture (or, short landscape, running down to the name)', Math.abs(mid - (halo.top + halo.height / 2)) < 12 || tall, Math.round(mid) + ' / ' + Math.round(halo.top + halo.height / 2));
      t.ok('no Last Called list in the panel', !visible($('sPrev')));
    }
  }
  if (innerWidth <= 600 && innerHeight > innerWidth) {
    const rc = [...$('sRecent').children], halo = $('sNow').querySelector('.s-halo').getBoundingClientRect();
    t.ok('4 recent call slots beside the picture', rc.length === 4 && rc.every(visible), rc.length);
    t.ok('recent calls run down the right side', new Set(rc.map(c => Math.round(c.getBoundingClientRect().left))).size === 1 &&
      rc[0].getBoundingClientRect().left > innerWidth / 2 && rc.every((c, i) => !i || c.getBoundingClientRect().top > rc[i - 1].getBoundingClientRect().top));
    t.ok('recent calls clear of the big picture', rc.every(c => c.getBoundingClientRect().left >= halo.right - 2), Math.round(halo.right) + ' / ' + Math.round(rc[0].getBoundingClientRect().left));
    t.ok('recent calls show their letter', rc.filter(c => !c.classList.contains('empty')).every(c => /^[A-Z]$/.test(c.querySelector('b').textContent)));
    t.ok('recent calls in view', rc.every(inView));
    t.ok('tabs stay clear of the bottom bar', $('sViewCards').getBoundingClientRect().bottom <= document.querySelector('.s-bar').getBoundingClientRect().top);
  }
  $('sCtl').click(); await wait(100);
  if (innerHeight <= 520) {
    const d = $('sDrawer').getBoundingClientRect();
    t.ok('Controls fill the width under the header (two columns)', d.left <= 1 && d.right >= innerWidth - 1 && d.bottom >= innerHeight - 1, JSON.stringify(d));
  }
  // New Game from the drawer (two taps) keeps presenter mode
  $('reset').click(); $('reset').click(); await wait(100);
  t.ok('New Game stays in presenter mode', !$('stage').hidden && count() === 0);
  t.ok('New Game closes Controls, back to the calling screen', $('sDrawer').hidden);
  $('sCtl').click(); await wait(50); $('sSetup').click(); await wait(50);
  t.ok('Game Setup opens over the screen and closes Controls', $('sDrawer').hidden && !$('info').hidden && $('stage').contains($('info')) && inView($('infoX')));
  $('infoX').click(); await wait(50);
  t.ok('Game Setup closes', $('info').hidden);
  $('sDrawerX').click(); $('sNext').click(); key('q'); await wait(50); $('clearAskGo').click(); await wait(100);
  t.ok('Clear Boards stays in presenter mode', !$('stage').hidden && count() === 0);
}
