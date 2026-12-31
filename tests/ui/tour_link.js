// Game Setup → About These Games links to How It Works (tour.html), in a new tab: online, the page beside
// the caller on GitHub Pages; in a downloaded copy, the tour.html next to it.
// Share This Bingo, under it, has a QR code and link to the online caller itself (every game), for
// someone who wants the bingo for their own party: Show Big, Copy Link, Share.
// sizes: 390x844 1600x900 844x390
async function test(t) {
  await setup();
  $('info').hidden = false; await wait(150);
  const a = $('tourLink');
  a.scrollIntoView({block: 'center'}); await wait(100);
  t.ok('How It Works shows in Game Setup', !!a && visible(a) && /How It Works/.test(a.textContent));
  t.ok('this page (a local file) opens the tour.html beside it', location.protocol !== 'file:' || a.getAttribute('href') === 'tour.html', a.getAttribute('href'));
  t.ok('online it is the page beside the caller on GitHub Pages', tourHref('https://github.com/bh-automates/BingoGenerator', 'https:', true) === 'https://bh-automates.github.io/BingoGenerator/tour.html');
  t.ok('a fork links its own Pages site', tourHref('https://github.com/Some-One/MyBingo', 'https:', true) === 'https://some-one.github.io/MyBingo/tour.html');
  t.ok('a user-site repo is served at its root', tourHref('https://github.com/someone/someone.github.io', 'https:', true) === 'https://someone.github.io/tour.html');
  t.ok('a set’s own caller.html, downloaded, reaches the repo root', tourHref('', 'file:', false) === '../../../../tour.html');
  t.ok('it opens in a new tab, so the game stays open', a.target === '_blank' && /noopener/.test(a.rel));
  t.ok('it sits under the Source line in About These Games', a.closest('.panel.about') && a.closest('.panel.about').querySelector('#source').compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING);
  t.ok('it fits on screen', inView(a), JSON.stringify(a.getBoundingClientRect()));

  // Share This Bingo
  const home = 'https://bh-automates.github.io/BingoGenerator/', qr = $('appQr'), row = qr.closest('.pl-row');
  t.ok('the share link is the online caller itself, from any copy of the page', appLink() === home, appLink());
  t.ok('Share This Bingo sits in About These Games, after How It Works', row.closest('.panel.about') && a.compareDocumentPosition(qr) & Node.DOCUMENT_POSITION_FOLLOWING);
  row.scrollIntoView({block: 'center'}); await wait(100);
  t.ok('its QR code shows', !!qr.querySelector('svg.qr') && visible(qr));
  t.ok('the code and its buttons fit on screen', [qr, $('appBig'), $('appCopy')].every(inView) && $('info').scrollWidth <= $('info').clientWidth + 1,
    JSON.stringify(row.getBoundingClientRect()));
  t.ok('it is the same size as the player QR code', qr.getBoundingClientRect().width === 112 && getComputedStyle(qr).cursor === getComputedStyle($('plQr')).cursor);
  t.ok('Share hides where unsupported', $('appShare').hidden === !navigator.share);
  t.ok('the small code is not the player code', qr.innerHTML !== $('plQr').innerHTML);
  $('appBig').click(); await wait(60);
  const big = $('qrBig'), fitsBig = () => [...big.querySelectorAll('svg.qr, h2, p')].every(inView);
  t.ok('Show Big opens the same code big', !big.hidden && $('qrBigCode').innerHTML === qr.innerHTML);
  t.ok('it says what scanning gets you', /for your own party/.test($('qrBigP').textContent) && $('qrBigT').textContent === 'Picture Bingo' && /free/.test($('qrBigSub').textContent),
    $('qrBigT').textContent + ' | ' + $('qrBigP').textContent + ' | ' + $('qrBigSub').textContent);
  t.ok('the big code and its words fit on screen', fitsBig());
  key('Escape', $('qrBigX')); await wait(60);
  t.ok('Esc closes the code and leaves Game Setup open', big.hidden && !$('info').hidden);
  qr.click(); await wait(60);
  t.ok('tapping the small code shows it big too', !big.hidden && $('qrBigCode').innerHTML === qr.innerHTML);
  $('qrBigX').click();
  $('plBig').click(); await wait(60);
  t.ok('the player code still says to get a card', !big.hidden && /bingo card on your phone/.test($('qrBigP').textContent) && /^Cards 1/.test($('qrBigSub').textContent)
    && $('qrBigCode').innerHTML === $('plQr').innerHTML, $('qrBigP').textContent);
  $('qrBigX').click();
  $('appCopy').click(); await wait(1600);
  t.ok('Copy Link says Copied', /Copied/.test($('appCopy').textContent));
  await wait(1900);
  t.ok('then goes back to Copy Link', /Copy Link/.test($('appCopy').textContent));
}
