// The card pop-up from Cards and Winners (live update, Esc and tap-outside close it).
async function test(t) {
  await setup();
  callFirst(12);
  await present(); $('sViewCards').click(); await wait(100);
  document.querySelector('#sStatus [data-no="4"]').click();
  t.ok('presenter: card number opens its map', !$('sCard').hidden && $('sCardT').textContent === 'Card #4');
  $('sNext').click(); await wait(50);
  t.ok('map stays open and updates on a new call', !$('sCard').hidden);
  key('Escape');
  t.ok('Esc closes the map, stays in presenter', $('sCard').hidden && !$('stage').hidden);
  $('sViewWins').click(); await wait(100);
  const li = document.querySelector('#sStatus li[data-no]');
  t.ok('Winners list has entries', !!li);
  if (li) { li.click(); t.ok('a winner opens its card', /^Card #\d+$/.test($('sCardT').textContent)); $('sCard').click(); t.ok('tapping outside closes it', $('sCard').hidden); }
}
