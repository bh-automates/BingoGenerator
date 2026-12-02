// sizes: 390x701 844x247 1600x757
// The picture never changes size between calls: the fun fact sits in a fixed two-line box
// (long facts shrink to fit, short ones are centered). Also: the tab order.
async function test(t) {
  await setup(); $('chime').checked = false;
  t.ok('tabs in order: Master, Called, Cards, Winners', JSON.stringify([...document.querySelectorAll('.s-seg button')].map(b => b.textContent)) === JSON.stringify(['Master', 'Called', 'Cards', 'Winners']));
  await present();
  const sizes = new Set(), boxes = new Set(); let fitsAll = true, shrunk = false;
  for (let i = 0; i < 12; i++) {
    $('sNext').click(); await wait(30);
    const pic = $('sNow').querySelector('.s-halo').getBoundingClientRect(), box = $('sNow').querySelector('.s-fact'), sp = box.firstChild;
    sizes.add(Math.round(pic.width) + 'x' + Math.round(pic.top)); boxes.add(Math.round(box.getBoundingClientRect().height));
    if (sp.offsetHeight > box.clientHeight + 1) fitsAll = false;
    if (sp.style.fontSize) shrunk = true;
  }
  t.ok('picture keeps its size and place', sizes.size <= 2, [...sizes].join(' '));   // a long name can wrap once
  t.ok('fact box keeps its height', boxes.size === 1, [...boxes].join(' '));
  t.ok('every fact fits its two lines', fitsAll);
  $('showFacts').click(); await wait(30);
  t.ok('no fact box with facts off', !$('sNow').querySelector('.s-fact'));
  $('showFacts').click();
}
