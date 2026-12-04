// A player link to a game that isn't here: the message sits centred, at any screen shape.
// query: ?play=nope%2Fnope&win=line
// sizes: 390x844 844x390
async function test(t) {
  await wait(300);
  const m = document.querySelector('.p-msg'), r = m && m.getBoundingClientRect();
  t.ok('the message shows', !!m && /isn’t here/.test(m.textContent));
  t.ok('it is centred and not squeezed into a column', !!r && Math.abs((r.left + r.right) / 2 - innerWidth / 2) < 12 && r.width >= Math.min(innerWidth - 40, 500), r && Math.round(r.left) + ' ' + Math.round(r.width));
}
