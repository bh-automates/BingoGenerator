// New game button (same width, "Clear Boards?", times out) and the pause button's hover hook.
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
  t.ok('the pause button has hover colours', $('sPause').classList.contains('pausebtn'));
}
