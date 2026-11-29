// sizes: 390x844 844x390 1600x900
// The premium look: top bar fits, no sideways scrolling, keyboard hints only with a keyboard,
// switches and pattern tiles work like the checkboxes behind them.
async function test(t) {
  await setup();
  callFirst(9);
  await wait(200);
  const phone = innerWidth <= 600;
  t.ok('no sideways scroll', document.documentElement.scrollWidth <= innerWidth + 1, document.documentElement.scrollWidth + ' > ' + innerWidth);
  const tb = document.querySelector('.topbar');
  t.ok('top bar shown', visible(tb));
  t.ok('top bar buttons in view', [...tb.querySelectorAll('.btn')].filter(visible).every(inView));
  t.ok('count pill reads N / total', /^9 \/ \d+ called$/.test($('count').textContent.trim()), $('count').textContent);
  t.ok('progress bar moves', parseFloat($('countBar').style.width) > 0, $('countBar').style.width);
  const kh = document.querySelector('#next .kh') || document.querySelector('.kh');
  t.ok('key hints only with a keyboard', phone ? !visible(kh) : true);
  const sw = $('auto');
  t.ok('auto-call is a switch', sw.classList.contains('switch') && getComputedStyle(sw).appearance === 'none');
  const tile = $('winX').closest('.ptile');
  const before = $('winX').checked;
  tile.click(); await wait(50);
  t.ok('pattern tile toggles its checkbox', $('winX').checked !== before);
  tile.click(); await wait(50);
  $('secsChip').click(); await wait(50);
  t.ok('timing chip opens the picker', !$('secsPick').hidden);
  $('qsecs').querySelector('[data-s="10"]').click(); await wait(50);
  t.ok('timing picker sets seconds', $('secs').value === '10' && /10s/.test($('secsChip').textContent), $('secsChip').textContent);
  $('secsChip').click(); await wait(50);
  t.ok('called tile has a faint check', getComputedStyle(document.querySelector('.tile.on'), '::after').opacity === '0.22');
  scrollTo(0, 0); await wait(400);
}
