// Game Setup → About These Games links to How It Works (tour.html on GitHub Pages), in a new tab.
// sizes: 390x844 1600x900
async function test(t) {
  await setup();
  $('info').hidden = false; await wait(150);
  const a = $('tourLink');
  a.scrollIntoView({block: 'center'}); await wait(100);
  t.ok('How It Works shows in Game Setup', !!a && visible(a) && /How It Works/.test(a.textContent));
  t.ok('it points at tour.html beside the online caller', a.href === 'https://bh-automates.github.io/BingoGenerator/tour.html', a.href);
  t.ok('it opens in a new tab, so the game stays open', a.target === '_blank' && /noopener/.test(a.rel));
  t.ok('it sits under the Source line in About These Games', a.closest('.panel.about') && a.closest('.panel.about').querySelector('#source').compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING);
  t.ok('it fits on screen', inView(a), JSON.stringify(a.getBoundingClientRect()));
}
