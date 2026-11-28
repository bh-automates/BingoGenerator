// Check a card (open, tap again or x to close) and the presenter card pop-up from
// All cards and Winners (live update, Esc and tap-outside close it).
async function test(t) {
  await setup();
  callFirst(12);
  document.querySelector('#cardgrid button[data-no="3"]').click();
  t.ok('tapping a card number shows its map', !$('checkOut').hidden && !!$('mini').innerHTML);
  document.querySelector('#cardgrid button[data-no="3"]').click();
  t.ok('tapping the same number again closes it', $('checkOut').hidden && $('cardno').value === '');
  document.querySelector('#cardgrid button[data-no="5"]').click(); $('checkX').click();
  t.ok('x closes the card', $('checkOut').hidden);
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
