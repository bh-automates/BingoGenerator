// Game Setup → About These Games links to How It Works (tour.html), in a new tab: online, the page beside
// the caller on GitHub Pages; in a downloaded copy, the tour.html next to it.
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
}
