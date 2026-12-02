// The caller screen at every screen shape: nothing overlaps, nothing is off screen,
// and the All cards and Called panels fit without a scrollbar (drawer open or closed).
// sizes: 390x701 844x247 932x287 820x1037 1180x677 1600x757 1920x937
async function test(t) {
  await setup();
  $('winCorners').checked = true; $('winCorners').onchange();
  callFirst(21);
  $('auto').checked = true; $('auto').onchange(); $('sPause').click();
  await present();
  for (const v of ['sViewCards', 'sViewBoard']) { $(v).click(); await wait(100); t.ok(v + ' fits without scrolling', fits($('sStatus'))); }
  t.ok('bottom controls do not overlap', overlaps(['sNext', 'sPause', 'sUndo', 'sCd']) === 0);
  t.ok('header buttons do not overlap', overlaps(['sHelp', 'sCtl', 'sFull']) === 0);
  t.ok('title does not run into the buttons', ['sT', 'sSt', 'sCountTop'].every(a => ['sHelp', 'sCtl', 'sFull'].every(b => overlaps([a, b]) === 0)));
  const off = ['sNext', 'sPause', 'sUndo', 'sCtl', 'sFull'].map($).filter(e => visible(e) && !inView(e)).map(e => e.id);
  t.ok('no button is off screen', off.length === 0, off.join(', '));
  $('sCtl').click(); await wait(100);
  t.ok('Called board still fits with Controls open', fits($('sStatus')));
  t.ok('Controls drawer is on screen', inView($('sDrawer')));
}
