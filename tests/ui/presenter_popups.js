// Every pop-up lives inside the full-screen element, Esc closes pop-ups and never closes the
// caller screen, and leaving full screen with a pop-up open closes the pop-up.
// budget: 9000
async function test(t) {
  await setup();
  callFirst(8);
  await present();
  const st = $('stage');
  t.ok('pop-ups move inside the presenter screen', ['toast', 'snack', 'help', 'clearAsk', 'qrBig'].every(id => st.contains($(id))));
  const escCheck = async (name, open, isClosed) => { await open(); key('Escape'); t.ok('Esc closes ' + name, isClosed() && !st.hidden, st.hidden ? 'exited presenter' : 'still open'); };
  await escCheck('the card map', async () => { $('sViewCards').click(); await wait(50); document.querySelector('#sStatus [data-no="3"]').click(); }, () => $('sCard').hidden);
  await escCheck('Clear the boards', async () => key('q'), () => $('clearAsk').hidden);
  await escCheck('keyboard help', async () => key('?'), () => $('help').hidden);
  await escCheck('the Controls drawer', async () => $('sCtl').click(), () => $('sDrawer').hidden);
  await escCheck('the QR code', async () => { $('sCtl').click(); $('dQr').click(); }, () => $('qrBig').hidden);
  await escCheck('a picture name', async () => { $('sViewBoard').click(); await wait(50); document.querySelector('#sStatus .s-mb .t').click(); }, () => $('sTip').hidden);
  $('sCtl').click(); document.dispatchEvent(new Event('fullscreenchange'));
  t.ok('leaving full screen with a pop-up open closes it', $('sDrawer').hidden && !st.hidden);
  await wait(1000);
  key('Escape');
  t.ok('Esc with nothing open keeps the caller screen', !st.hidden);
  $('sSetup').click(); await wait(30);
  await escCheck('Game Setup', async () => {}, () => $('info').hidden);
  t.ok('Game Setup lives inside the full-screen element', st.contains($('info')));
}
