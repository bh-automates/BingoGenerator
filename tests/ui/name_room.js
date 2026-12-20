// The big call name never cuts off letters: its box is at least as tall as the font's own ascent +
// descent, so g, j, p, q, y (and accents) show in full at every screen shape, even after fitName shrinks it.
// The extra room never runs into the fun fact under it.
// sizes: 390x844 360x640 844x390 568x320 1024x768 1300x757 1600x900 1920x1080
// budget: 20000
async function test(t) {
  await setup();
  const ctx = document.createElement('canvas').getContext('2d'), bad = [], hit = [];
  for (let i = 0; i < 12; i++) {
    key(' '); await wait(150);
    const el = $('sNow').querySelector('.s-call'); if (!el) continue;
    const cs = getComputedStyle(el), txt = el.querySelector('span');
    ctx.font = cs.fontWeight + ' ' + getComputedStyle(txt).fontSize + ' ' + cs.fontFamily;
    const m = ctx.measureText(txt.textContent), need = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent;
    if (el.clientHeight + 1 < need) bad.push(txt.textContent + ' ' + el.clientHeight + '<' + need.toFixed(1));
    const fact = $('sNow').querySelector('.s-fact');
    if (fact && fact.offsetParent) {   // the name's box, padding included, ends above the fact's box
      const a = el.getBoundingClientRect(), b = fact.getBoundingClientRect(), f = fact.firstChild && fact.firstChild.getBoundingClientRect();
      if (a.bottom > b.top + 0.5 || (f && a.bottom > f.top + 0.5)) hit.push(txt.textContent + ' ' + a.bottom.toFixed(1) + '>' + b.top.toFixed(1));
    }
  }
  t.ok('every called name has room for its letters above and below', !bad.length, bad.join(' | '));
  t.ok('the name never overlaps the fun fact below it', !hit.length, hit.join(' | '));
  t.ok('(setup) fun facts were showing', !!$('sNow').querySelector('.s-fact'));
}
