// First run (fresh browser): Game Setup opens so the right set gets picked, and the screen behind it
// shows tab 1 (Master), so a new caller sees what's in the game when Game Setup closes.
// sizes: 390x701 1600x757
async function test(t) {
  await wait(300);
  t.ok('Game Setup is open on the first run', !$('info').hidden);
  const on = [...document.querySelectorAll('.s-seg button')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.textContent);
  t.ok('the Master tab is chosen behind it', on.length === 1 && on[0] === 'Master', on.join(','));
  $('info').hidden = true; await wait(100);
  t.ok('closing Game Setup shows the Master board', !!document.querySelector('#sStatus .s-mb, #sStatus .s-mb2'));
}
