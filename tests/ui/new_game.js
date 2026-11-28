// New game button (same width, "Clear Boards?", times out), pause hover hooks,
// presenter survives a dark screen, and presenter reopens after a reload.
// budget: 9000
async function test(t) {
  await setup();
  const gtog = document.querySelector('.tog[data-sec="game"]');
  if (gtog.getAttribute('aria-expanded') === 'false') gtog.click();
  const b = $('reset'), w0 = b.getBoundingClientRect().width;
  b.click(); await wait(50);
  t.ok('New game keeps its width when armed', w0 === b.getBoundingClientRect().width, w0 + ' vs ' + b.getBoundingClientRect().width);
  t.ok('armed text is "Clear Boards?"', b.classList.contains('armed') && b.querySelector('.rb').textContent === 'Clear Boards?');
  await wait(3200);
  t.ok('disarms after 3 seconds', !b.classList.contains('armed'));
  t.ok('pause buttons have hover colours', ['pause', 'sPause', 'mPause'].every(id => $(id).classList.contains('pausebtn')));
  await present();
  t.ok('presenter remembered for a reload', sessionStorage.getItem('bingo-caller:presenting') === '1');
  document.dispatchEvent(new Event('visibilitychange')); document.dispatchEvent(new Event('fullscreenchange'));
  t.ok('screen going dark does not exit presenter', !$('stage').hidden);
}
