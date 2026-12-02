// Names off (Standard Bingo, where the number is the picture): the card pop-up, the Called list and
// the named Master board show pictures without the repeated name. Called pills always carry the
// letter as a corner badge (like the recent calls), then the picture, the name and the call order;
// with names off the letter sits inside the pill instead, before the picture. A set with names on keeps them.
// sizes: 390x701 1600x757
// budget: 12000
async function test(t) {
  await setup();
  const open = async (theme, word) => {
    $('themeSel').value = theme; $('themeSel').onchange(); await wait(50);
    const id = [...$('setSel').options].map(o => o.value).find(v => v.includes(word));
    $('setSel').value = id; $('setSel').onchange(); await wait(50);
  };
  const tab = async name => { [...document.querySelectorAll('.s-seg button')].find(b => b.textContent === name).click(); await wait(50); };
  const pill = () => document.querySelector('#sStatus .s-cl span');

  // --- a set with names on (Christmas)
  await open('christmas', 'classic');
  await present();
  for (let i = 0; i < 3; i++) { $('sNext').click(); await wait(250); }
  await tab('Called');
  let p = pill();
  const pb = p && p.querySelector('b').getBoundingClientRect(), pr = p && p.getBoundingClientRect();
  t.ok('names on: letter badge sits on the top-left corner', pb && pb.left < pr.left && pb.top < pr.top);
  const lastName = $('sNow').querySelector('.s-call span').textContent;
  t.ok('names on: newest pill shows the name', p && p.textContent.includes(lastName), (p && p.textContent) + ' / ' + lastName);
  t.ok('names on: card pop-up shows names', cardView(1).mini.includes('<span>'));
  $('reset').click(); $('reset').click(); await wait(50);

  // --- Standard Bingo (names off)
  await open('standard-bingo', 'classic-15');
  t.ok('Standard Bingo sets have names off', window.__dbg.G.labels === false);
  for (let i = 0; i < 3; i++) { $('sNext').click(); await wait(250); }
  await tab('Called');
  p = pill();
  const txt = p ? [...p.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim() : 'missing';
  t.ok('names off: pill shows only badge, picture and call order', p && !!p.querySelector('svg') && txt === '' && /^#\d+$/.test(p.querySelector('small').textContent), txt);
  const b = p && p.querySelector('b').getBoundingClientRect(), r = p && p.getBoundingClientRect();
  const s = p && p.querySelector('svg').getBoundingClientRect();
  t.ok('names off: letter sits inside the pill, before the picture', b && b.left >= r.left && b.top >= r.top && b.bottom <= r.bottom && b.right <= s.left + 1,
       b && JSON.stringify([b.left, b.top, r.left, r.top, s.left]));
  const mini = cardView(1).mini;
  t.ok('names off: card pop-up shows pictures only', !mini.includes('<span>') && mini.includes('nolabels'));
  await tab('Master');
  const named = document.querySelector('#sStatus .s-mb.named');
  if (named) t.ok('names off: named Master board shows no names', !named.querySelector('.nm'));
  // the call itself still shows letter + number, big
  t.ok('the current call shows the letter and number', /^[BINGO]\s*\d+$/.test($('sNow').querySelector('.s-call').textContent.trim()), $('sNow').querySelector('.s-call').textContent);
  await tab('Called');
}
