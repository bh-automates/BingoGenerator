// Controls on a phone on its side: Call Settings and Game Settings side by side; the Game Setup link
// sits at the top of the Game Settings column and scrolls with it; the close button and a Game Setup
// gear under it stay put while the settings scroll, and the gear opens Game Setup. Elsewhere the gear
// is hidden and the layout is as before. (Page = window - 143: 332 and 270 px tall.)
// sizes: 867x475 667x413 1600x900
async function test(t) {
  await setup(); await present();
  $('sCtl').click(); await wait(150);
  const d = $('sDrawer'), r = el => el.getBoundingClientRect();
  if (innerHeight > 520) { t.ok('laptop: no extra gear in Controls', !visible($('sSetupG'))); return; }
  const call = $('dCall').closest('.dcol'), game = $('dGame').closest('.dcol'), setupBar = $('sSetup').closest('.dsetup');
  t.ok('Call Settings and Game Settings side by side', r(call).right <= r(game).left && Math.abs(r(call).top - r(setupBar).top) < 4,
       [r(call).left, r(call).right, r(game).left, r(call).top, r(setupBar).top].map(Math.round).join());
  t.ok('Game Setup link sits at the top of the Game Settings column', r(setupBar).bottom <= r(game).top + 1 && Math.abs(r(setupBar).left - r(game).left) < 2);
  const x0 = r($('sDrawerX')), g0 = r($('sSetupG')), s0 = r(setupBar).top;
  t.ok('the gear sits under the close button', visible($('sSetupG')) && g0.top >= x0.bottom && Math.abs(g0.left - x0.left) < 2);
  d.scrollTop = d.scrollHeight; await wait(50);
  t.ok('settings scroll', d.scrollTop > 0, d.scrollTop + '/' + d.scrollHeight);
  t.ok('close button and gear stay put while scrolling', Math.abs(r($('sDrawerX')).top - x0.top) < 1 && Math.abs(r($('sSetupG')).top - g0.top) < 1,
       [x0.top, r($('sDrawerX')).top, g0.top, r($('sSetupG')).top].map(Math.round).join());
  t.ok('the Game Setup link scrolls with the settings', r(setupBar).top < s0 - 5);
  $('sSetupG').click(); await wait(100);
  t.ok('the gear opens Game Setup and closes Controls', !$('info').hidden && d.hidden);
}
