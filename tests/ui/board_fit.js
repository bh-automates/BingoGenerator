// Master board, 15 per letter, phone on its side (not full screen): the board fits with no
// overflow; near ties go to two halves rather than one long sideways row that sits a pixel or two
// from the edge; and if a real device still spills over (rounding, safe areas), the board redraws
// smaller or as halves.  Page heights are size - 143 (300 and 320 px pages here).
// sizes: 667x443 844x463 932x443 932x463
// budget: 8000
async function test(t) {
  await setup();
  $('themeSel').value = 'standard-bingo'; $('themeSel').onchange(); await wait(50);
  const id = [...$('setSel').options].map(o => o.value).find(v => v.includes('classic-15'));
  $('setSel').value = id; $('setSel').onchange(); await wait(50);
  await present();
  [...document.querySelectorAll('.s-seg button')].find(b => b.textContent === 'Master').click(); await wait(80);
  const box = document.querySelector('.s-status');
  const mode = () => box.querySelector('.s-mb2') ? 'halves' : /repeat\(15/.test((box.querySelector('.s-mb') || {style: {}}).style.gridTemplateColumns || '') ? 'down' : 'across';
  const over = () => { const b = box.getBoundingClientRect(), ts = box.querySelectorAll('.t'), l = ts[ts.length - 1].getBoundingClientRect();
    return Math.max(box.scrollWidth - box.clientWidth, box.scrollHeight - box.clientHeight, Math.ceil(l.right - b.right - 0.5), Math.ceil(l.bottom - b.bottom - 0.5)); };
  const info = () => innerWidth + 'x' + innerHeight + ' ' + mode() + ' over ' + over();
  t.ok('board fits with no overflow', over() <= 0 && !box.classList.contains('scroll'), info());
  if (innerHeight >= 310) t.ok('near tie at a 320px page: two halves, not a sideways row', mode() === 'halves', info());
  // simulate a device that has a few px less than measured
  const st = document.createElement('style'); st.textContent = '.s-status .s-mb,.s-status .s-mb2{margin-left:24px}';
  document.head.appendChild(st); window.__dbg.rss(); await wait(30);
  t.ok('safety net: still fits when the device has less room than measured', over() <= 0, info());
  st.remove(); window.__dbg.rss();
}
