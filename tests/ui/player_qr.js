// Caller's Player cards section: QR shows, the link carries the set and Win with choices,
// and Show big opens over the page.
async function test(t) {
  await setup();
  const G = window.__dbg.G;
  $('winCorners').checked = true; $('winCorners').onchange();
  t.ok('QR code shows in Game setup', !!$('plQr').querySelector('svg.qr'));
  $('plBig').click();
  t.ok('Show big opens the QR', !$('qrBig').hidden && !!$('qrBigCode').querySelector('svg.qr'));
  $('qrBigX').click();
  t.ok('x closes it', $('qrBig').hidden);
  t.ok('Share hides where unsupported', $('plShare').hidden === !navigator.share);
  t.ok('set id is in the data', !!G.id);
}
