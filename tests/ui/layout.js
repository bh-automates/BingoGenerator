// The caller screen at every screen shape: nothing overlaps, nothing is off screen,
// and the All cards and Called panels fit without a scrollbar (drawer open or closed).
// sizes: 390x844 844x390 932x430 820x1180 1180x820 1600x900 1920x1080
async function test(t) {
  await setup();
  $('winCorners').checked = true; $('winCorners').onchange();
  callFirst(21);
  $('auto').checked = true; $('auto').onchange(); $('pause').click();
  await present();
  for (const v of ['sViewCards', 'sViewBoard']) { $(v).click(); await wait(100); t.ok(v + ' fits without scrolling', fits($('sStatus'))); }
  t.ok('bottom controls do not overlap', overlaps(['sNext', 'sPause', 'sUndo', 'sCd']) === 0);
  t.ok('header buttons do not overlap', overlaps(['sHelp', 'sCtl', 'sSetup', 'sFull']) === 0);
  t.ok('title does not run into the buttons', ['sT', 'sSt', 'sCountTop'].every(a => ['sHelp', 'sCtl', 'sSetup', 'sFull'].every(b => overlaps([a, b]) === 0)));
  const off = ['sNext', 'sPause', 'sUndo', 'sCtl', 'sSetup', 'sFull'].map($).filter(e => visible(e) && !inView(e)).map(e => e.id);
  t.ok('no button is off screen', off.length === 0, off.join(', '));
  $('sCtl').click(); await wait(100);
  t.ok('Called board still fits with Controls open', fits($('sStatus')));
  t.ok('Controls drawer is on screen', inView($('sDrawer')));
}
