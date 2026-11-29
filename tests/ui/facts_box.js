// sizes: 390x844 844x390 1600x900
// The picture never changes size between calls: the fun fact sits in a fixed two-line box
// (long facts shrink to fit, short ones are centered). Also: Master Board's chevron is on the
// right, and the card pop-up is dark in Dark Presenter.
async function test(t) {
  await setup(); $('chime').checked = false;
  const tog = document.querySelector('.tog[data-sec=board]'), tri = tog.querySelector('.tri');
  t.ok('Master Board chevron on the right', tri.getBoundingClientRect().left > tog.getBoundingClientRect().left + tog.getBoundingClientRect().width / 2);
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
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change'));
  $('sViewCards').click(); await wait(50); document.querySelector('#sStatus [data-no="2"]').click(); await wait(50);
  t.ok('card pop-up is dark in Dark Presenter', getComputedStyle($('sCard').querySelector('.s-card-in')).backgroundColor === 'rgb(27, 28, 33)');
  t.ok('card pop-up title readable', getComputedStyle($('sCardT')).color === 'rgb(242, 241, 238)');
  key('Escape'); $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));
}
