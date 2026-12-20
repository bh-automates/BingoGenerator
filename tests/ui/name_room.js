// The big call name never cuts off letters, whatever font the device has: with Inter (the test
// machine), DejaVu Sans (long descenders, like a Mac's system font), Fira Sans and FreeSans, every
// letter's ink (g, j, p, q, y below, accents and capitals above) sits inside the name's box, measured
// from the real baseline. The box never runs into the fun fact under it.
// sizes: 390x844 360x640 844x390 568x320 1024x768 1300x757 1600x900 1920x1080
// budget: 30000
async function test(t) {
  await setup();
  const ctx = document.createElement('canvas').getContext('2d'), bad = [], hit = [];
  const style = document.createElement('style'); document.head.appendChild(style);
  const fonts = ['Inter', 'DejaVu Sans', 'Fira Sans', 'FreeSans'];
  // calls with descenders and capitals first, then a few more
  for (let i = 0; i < 8; i++) {
    key(' '); await wait(150);
    for (const font of fonts) {
      style.textContent = '.stage .s-call > span{font-family:"' + font + '" !important}';
      renderStage(); await wait(60);
      const el = $('sNow').querySelector('.s-call'); if (!el) continue;
      const span = el.querySelector('span'), word = span.textContent + ' Ágjpqy';   // the worst letters too
      const probe = document.createElement('i'); probe.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline';
      span.appendChild(probe);
      const base = probe.getBoundingClientRect().top; probe.remove();
      const cs = getComputedStyle(span); ctx.font = cs.fontWeight + ' ' + cs.fontSize + ' "' + font + '"';
      const m = ctx.measureText(word), box = el.getBoundingClientRect();
      const below = box.bottom - base, above = base - box.top;
      // measureText rounds ink up to whole pixels, so allow 1 px
      if (m.actualBoundingBoxDescent > below + 1 || m.actualBoundingBoxAscent > above + 1)
        bad.push(font + ' "' + span.textContent + '": ink ' + m.actualBoundingBoxAscent.toFixed(1) + '/' + m.actualBoundingBoxDescent.toFixed(1) + ' room ' + above.toFixed(1) + '/' + below.toFixed(1));
      const fact = $('sNow').querySelector('.s-fact');
      if (fact && fact.offsetParent && box.bottom > fact.getBoundingClientRect().top + 0.5) hit.push(font + ' "' + span.textContent + '"');
    }
  }
  style.remove(); renderStage();
  t.ok('every letter fits inside the name, above and below, in four fonts', !bad.length, bad.slice(0, 6).join(' | '));
  t.ok('the name never overlaps the fun fact below it', !hit.length, hit.slice(0, 6).join(' | '));
  t.ok('(setup) fun facts were showing', !!$('sNow').querySelector('.s-fact'));
}
