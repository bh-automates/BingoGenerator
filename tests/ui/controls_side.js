// Controls on every screen: the close button and the Game Setup gear under it sit top right and stay
// put while the settings scroll; Game Setup is also the last button in Game Settings (after Undo and
// New Game) and folds away with that section; both open Game Setup. On a phone on its side Call
// Settings and Game Settings sit side by side. A picked Win With pattern is green in every theme. (Sizes are page sizes: 332 and 270 px tall.)
// sizes: 867x332 667x270 390x701 1600x757
async function test(t) {
  await setup(); await present();
  $('sCtl').click(); await wait(150);
  const d = $('sDrawer'), body = $('sDrawerBody'), r = el => el.getBoundingClientRect(), sz = innerWidth + 'x' + innerHeight;
  const x0 = r($('sDrawerX')), g0 = r($('sSetupG')), dr = r(d);
  t.ok('close button top right of Controls', Math.abs(x0.top - dr.top - 8) < 2 && Math.abs(dr.right - x0.right - 8) < 2, sz + ' ' + [x0.top, dr.top, x0.right, dr.right].map(Math.round).join());
  t.ok('the gear sits under the close button', visible($('sSetupG')) && g0.top >= x0.bottom && Math.abs(g0.left - x0.left) < 2, sz);
  const last = $('dGame').lastElementChild;
  t.ok('Game Setup is the last button in Game Settings', last.contains($('sSetup')) && !!$('sSetup').closest('#dGame'));
  if (innerWidth > innerHeight && innerHeight <= 520) {
    const call = $('dCall').closest('.dcol'), game = $('dGame').closest('.dcol');
    t.ok('on its side: Call Settings and Game Settings side by side', r(call).right <= r(game).left && Math.abs(r(call).top - r(game).top) < 4, sz);
  }
  body.scrollTop = body.scrollHeight; await wait(50);
  if (body.scrollHeight > body.clientHeight + 4) t.ok('settings scroll', body.scrollTop > 0, sz);
  t.ok('close button and gear stay put while scrolling', Math.abs(r($('sDrawerX')).top - x0.top) < 1 && Math.abs(r($('sSetupG')).top - g0.top) < 1, sz);
  t.ok('the scrolled settings never run under the close button and gear', r(body).right - parseFloat(getComputedStyle(body).paddingRight) <= x0.left + 1, sz);
  // Call Settings order: ... Show Bingo Count, Chime on Bingo, Bingo Pop-Up
  const ids = [...$('dCall').querySelectorAll('input.switch')].map(i => i.id), ci = ids.indexOf('chime');
  t.ok('Show Bingo Count, Chime on Bingo, Bingo Pop-Up in a row in Call Settings', ci > 0 && ids[ci - 1] === 'sShowCount' && ids[ci + 1] === 'sBingoPop' &&
       !$('dGame').querySelector('#sShowCount, #sBingoPop'), ids.join(','));
  // both sections folded: Controls is still tall enough for the close button and the gear
  const togs = [...document.querySelectorAll('#sDrawer .tog')];
  togs.forEach(b => { if (b.getAttribute('aria-expanded') === 'true') b.click(); }); await wait(60);
  const df = r(d), gf = r($('sSetupG'));
  t.ok('both sections folded: the close button and gear still fit inside Controls', gf.bottom <= df.bottom - 4 && r($('sDrawerX')).top >= df.top,
       sz + ' gear bottom ' + Math.round(gf.bottom) + ' / Controls bottom ' + Math.round(df.bottom));
  togs.forEach(b => b.click()); await wait(60);
  // Game Setup folds away with Game Settings
  const tog = document.querySelector('#sDrawer .tog[data-sec=game]');
  tog.click(); await wait(50);
  t.ok('Game Setup folds away with Game Settings', !visible($('sSetup')));
  tog.click(); await wait(50);
  $('sSetupG').click(); await wait(100);
  t.ok('the gear opens Game Setup and closes Controls', !$('info').hidden && d.hidden);
  $('info').hidden = true; $('sCtl').click(); await wait(100);
  $('sSetup').scrollIntoView(); $('sSetup').click(); await wait(100);
  t.ok('the Game Setup button opens Game Setup too', !$('info').hidden && d.hidden);
  // Win With: a picked pattern is green in every theme (not the theme's colour), light and Dark
  $('info').hidden = true;
  const tile = id => $(id).closest('.ptile'), css = el => getComputedStyle(el);
  $('winLine').checked = true; $('winX').checked = false; $('winLine').onchange();
  for (const theme of ['christmas', 'standard-bingo']) {
    $('themeSel').value = theme; $('themeSel').onchange(); await wait(50);
    for (const dark of [false, true]) {
      $('sDark').checked = dark; $('sDark').dispatchEvent(new Event('change')); await wait(20);
      const on = tile('winLine'), off = tile('winX'), lit = on.querySelector('rect.on');
      const want = dark ? ['rgb(69, 176, 100)', 'rgb(23, 48, 31)'] : ['rgb(30, 123, 58)', 'rgb(231, 244, 234)'];
      t.ok('Win With: picked tile is green (' + theme + (dark ? ', Dark' : '') + ')',
           css(on).borderTopColor === want[0] && css(on).backgroundColor === want[1] && css(lit).fill === want[0] && css(off).borderTopColor !== want[0],
           sz + ' ' + [css(on).borderTopColor, css(on).backgroundColor, css(lit).fill, css(off).borderTopColor].join(' / '));
    }
  }
  $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
}
