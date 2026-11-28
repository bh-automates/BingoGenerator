// Keyboard: Z undoes (U doesn't), Q asks before clearing, Q twice or Clear Boards clears.
async function test(t) {
  await setup();
  callFirst(4);
  key('z'); t.ok('Z undoes the last call', count() === 3, count());
  key('u'); t.ok('U no longer undoes', count() === 3, count());
  key('q'); t.ok('Q opens "Clear the boards?"', !$('clearAsk').hidden);
  t.ok('Q alone does not clear', count() === 3);
  key(' '); t.ok('other keys do nothing while it is open', count() === 3);
  key('Escape'); t.ok('Esc closes it', $('clearAsk').hidden);
  key('q'); $('clearAskX').click(); t.ok('x closes it', $('clearAsk').hidden && count() === 3);
  key('q'); key('q'); t.ok('Q twice clears the boards', count() === 0 && $('clearAsk').hidden);
  callFirst(2); key('q'); $('clearAskGo').click(); t.ok('Clear Boards clears', count() === 0);
}
