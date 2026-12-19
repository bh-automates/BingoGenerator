// First run (fresh browser): Game Setup stays closed so the game and its pictures show (the start
// screen names the game and has Change), with tab 1 (Master) showing what's in the game.
// sizes: 390x701 1600x757
async function test(t) {
  await wait(300);
  t.ok('Game Setup stays closed on the first run', $('info').hidden);
  const on = [...document.querySelectorAll('.s-seg button')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.textContent);
  t.ok('the Master tab is chosen', on.length === 1 && on[0] === 'Master', on.join(','));
  t.ok('the Master board shows', !!document.querySelector('#sStatus .s-mb, #sStatus .s-mb2'));
  t.ok('the start screen offers Change', /Change/.test($('sStartSetup').textContent));
}
