// A phone on its side, not full screen, with the browser and system bars showing. Modeled on a
// OnePlus 12R in Chrome (915x412 before bars): status bar ~24, address bar ~56, and the 3-button
// navigation bar (~48) on the side (867 wide, or 835 with the camera cutout) or along the bottom
// (284 tall); plus smaller phones. Page size = window - 143 (see Tests in the bingo-dev skill).
// With 15 per letter: the Master board fits with no scrolling; the recent-call chips' pictures are
// at least twice their letter badge and don't overlap the picture, the name or Call Next; and a
// set without fun facts keeps no empty fact box.
// sizes: 867x475 835x475 915x427 867x443 844x443 740x433 667x413
// budget: 9000
async function test(t) {
  await setup();
  $('themeSel').value = 'standard-bingo'; $('themeSel').onchange(); await wait(50);
  const id = [...$('setSel').options].map(o => o.value).find(v => v.includes('classic-15'));
  $('setSel').value = id; $('setSel').onchange(); await wait(50);
  await present();
  for (let i = 0; i < 6; i++) { $('sNext').click(); await wait(300); }
  [...document.querySelectorAll('.s-seg button')].find(b => b.textContent === 'Master').click(); await wait(150);
  const sz = innerWidth + 'x' + innerHeight;
  const box = document.querySelector('.s-status'), ts = box.querySelectorAll('.t'), bb = box.getBoundingClientRect(), l = ts[ts.length - 1].getBoundingClientRect();
  t.ok('board: no scrolling', !box.classList.contains('scroll') && l.right <= bb.right + 0.5 && l.bottom <= bb.bottom + 0.5,
       sz + ' tile ' + Math.round(ts[0].getBoundingClientRect().width) + ' last ' + Math.round(l.right) + ',' + Math.round(l.bottom) + ' box ' + Math.round(bb.right) + ',' + Math.round(bb.bottom));
  t.ok('no empty fun-fact box for a set without facts', !document.querySelector('#sNow .s-fact'));
  const r = $('sRecent'), chips = [...r.querySelectorAll('.s-pv')], pv = chips[0], badge = pv.querySelector('b');
  const pic = pv.querySelector('svg').getBoundingClientRect().width, bw = badge.getBoundingClientRect().width;
  // ...unless the room runs out: then the column fills the height down to the name, or the width
  // right of the picture and the name
  const rr = r.getBoundingClientRect(), hb = document.querySelector('#sNow .s-halo').getBoundingClientRect(), cb = document.querySelector('#sNow .s-call').getBoundingClientRect();
  const full = rr.bottom >= cb.bottom - 3 || rr.left <= Math.max(hb.right, cb.right) + 12;
  t.ok('recent chips: picture at least twice its letter badge (or as big as the room allows)', pic >= 2 * bw - 0.5 || full,
       sz + ' picture ' + pic.toFixed(1) + ' badge ' + bw.toFixed(1) + ' col ' + Math.round(rr.top) + '-' + Math.round(rr.bottom) + ' name bottom ' + Math.round(cb.bottom));
  const hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  const others = ['#sNow .s-halo', '#sNow .s-call', '#sNext'].map(q => document.querySelector(q).getBoundingClientRect());
  t.ok('recent chips overlap nothing', chips.every(c => others.every(o => !hit(c.getBoundingClientRect(), o))), sz);
  t.ok('recent chips stay on screen', rr.bottom <= innerHeight && rr.top >= 0, sz);

  // a theme with names of every length: the chips never move or resize from call to call, and a
  // long name never runs under them
  $('reset').click(); $('reset').click(); await wait(50);
  $('themeSel').value = 'christmas'; $('themeSel').onchange(); await wait(50);
  $('sNext').click(); await wait(250);
  const slot = () => { const b = r.children[0].getBoundingClientRect(); return [b.left, b.top, b.width].map(Math.round).join(); };
  const seen = new Set(), clash = [];
  for (let i = 0; i < 10; i++) {
    $('sNext').click(); await wait(250);
    seen.add(slot());
    const c = document.querySelector('#sNow .s-call span').getBoundingClientRect();
    if ([...r.children].some(ch => hit(ch.getBoundingClientRect(), c))) clash.push(document.querySelector('#sNow .s-call span').textContent);
  }
  t.ok('recent chips never move or resize between calls', seen.size === 1, sz + ' ' + [...seen].join(' / '));
  t.ok('a long name never runs under the recent chips', !clash.length, sz + ' ' + clash.join(', '));
}
