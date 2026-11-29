// The header: on a phone on its side the title and pills sit on the buttons' centre line; the scene
// fades into the header with no wash over it, and in Dark Mode it's drawn as light grey outlines only.
// sizes: 844x533 932x573 1600x1043
async function test(t) {
  await setup();
  const mid = el => { const b = el.getBoundingClientRect(); return (b.top + b.bottom) / 2; };
  if (innerHeight <= 520) {
    const m = mid($('sFull'));
    t.ok('phone on its side: title and pills centred with the buttons', Math.abs(mid(document.querySelector('#sTop .ttl')) - m) <= 3 && Math.abs(mid(document.querySelector('#sCountTop .pill')) - m) <= 3,
      [mid(document.querySelector('#sTop .ttl')), mid(document.querySelector('#sCountTop .pill')), m].map(Math.round).join());
  } else {
    const sc = document.querySelector('#sTop .scene');
    t.ok('the scene fades out at its right edge, with no wash over it', !!sc && /gradient/.test(getComputedStyle(sc).maskImage || getComputedStyle(sc).webkitMaskImage) && getComputedStyle($('sTop'), '::after').backgroundImage === 'none');
    $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change')); await wait(30);
    const shapes = [...sc.querySelectorAll('path, circle, rect, polygon, ellipse')];
    const sky = sc.querySelector('[fill^="url(#sky"]');
    t.ok('Dark Mode: the scene is outlines only, light grey, no colour', shapes.length > 5 && shapes.every(e => getComputedStyle(e).fill === 'none') && shapes.filter(e => e !== sky).every(e => getComputedStyle(e).stroke === 'rgb(185, 183, 194)'));
    t.ok('Dark Mode: no box round the sky', !sky || getComputedStyle(sky).stroke === 'none');
    $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
  }
}
