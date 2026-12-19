// Start screen (option B): a row naming the game (picture, theme, set line) with Change, then "How are you playing?" over a phones card
// (QR code that opens Show Big) and a paper card (this set's two PDFs). It fits every screen shape,
// goes at the first call and comes back after New Game. Game Setup's About has Get Latest Version
// and a two-tap Reset This Device. With Restore showing it still fits. (Choosing theme and set: theme_gallery.)
// sizes: 390x844 844x390 1600x900 568x320 568x300 360x640 1300x757 1920x1080
// budget: 15000
async function test(t) {
  await setup();
  const st = () => document.querySelector('.s-start');
  const r = el => el.getBoundingClientRect();
  const nm = st().querySelector('.s-setup .sname');
  t.ok('the row names the theme, with pictures and cards', !!nm && nm.querySelector('b').textContent === $('themeSel').selectedOptions[0].textContent &&
    /\d+ pictures · \d+ cards$/.test(nm.querySelector('small').textContent), nm && nm.textContent);
  t.ok('the row has the theme\'s picture', !!st().querySelector('.s-setup .gth svg'));
  t.ok('the row has a labelled Change button', /Change/.test($('sStartSetup').textContent));
  t.ok('the Change button\'s label fits inside it', $('sStartSetup').scrollWidth <= $('sStartSetup').clientWidth + 1, $('sStartSetup').scrollWidth + '>' + $('sStartSetup').clientWidth);
  t.ok('"How are you playing?" heads two cards', /How are you playing/.test(st().textContent) && st().querySelectorAll('.s-way').length === 2);
  const pdf = [...st().querySelectorAll('.s-way a.btn')].map(a => a.getAttribute('href'));
  const setupPdf = [...$('printBtns').querySelectorAll('a')].map(a => a.getAttribute('href'));
  t.ok('the paper card links the same two PDFs as Game Setup', pdf.length === 2 && pdf.join() === setupPdf.join(), pdf.join(' '));

  const fits = (why, minQr) => {
    const top = r($('sTop')).bottom, side = r(document.querySelector('.s-side')), bar = r($('sNext'));
    const parts = [...st().querySelectorAll('.s-setup, .s-way, .s-startp, .s-restore')].filter(el => el.offsetParent);
    const portrait = innerWidth < innerHeight;
    const bad = parts.filter(el => { const b = r(el);
      return b.top < top - 1 || b.left < -1 || b.right > innerWidth + 1 || b.bottom > bar.top + 1 ||
        (portrait ? b.bottom > side.top + 1 : b.right > side.left + 1); });
    t.ok(why + 'every part fits on screen, clear of the panel and Call button', !bad.length, bad.map(e => e.className + ' ' + JSON.stringify(r(e))).join(' | '));
    const over = [...st().querySelectorAll('.s-setup, .s-way, .s-way .btn, .s-restore')].filter(el => el.offsetParent && el.scrollWidth > el.clientWidth + 1);
    t.ok(why + 'no text spills out of its box', !over.length, over.map(e => e.className + ' ' + e.scrollWidth + '>' + e.clientWidth).join(' | '));
    const qr = st().querySelector('.s-qr > svg'), zoom = st().querySelector('.s-zoom svg');
    t.ok(why + 'the QR code stays scannable (at least ' + minQr + ' px)', r(qr).width >= minQr, r(qr).width);
    t.ok(why + 'the enlarge badge stays small', r(zoom).width <= 20, r(zoom).width);
  };
  fits('', innerHeight <= 340 ? 80 : 90);

  // QR opens Show Big; Game Setup opens the panel
  $('sQrBig').click(); await wait(100);
  t.ok('tapping the QR code shows it big', !$('qrBig').hidden);
  showQrBig(false); await wait(50);
  $('sStartSetup').click(); await wait(100);
  t.ok('Game Setup opens from the start screen', !$('info').hidden);
  setInfo(false, true); await wait(50);

  // gone at the first call, back after New Game
  key(' '); await wait(300);
  t.ok('the start screen goes at the first call', !st());
  newGame(); await wait(400);
  t.ok('New Game brings the start screen back', !!st() && !!$('sStartSetup'));
  // an older game waiting for Restore (no calls for 7 hours): the start screen still fits
  const G0 = __dbg.G, KEY = 'bingo-caller:' + G0.id + ':' + boardNames().length + ':' + G0.cards.length;
  localStorage.setItem(KEY, JSON.stringify({called: boardNames().slice(0, 5), scene: 0, round: 0, at: Date.now() - 7 * 3600 * 1000}));
  __dbg.load(G0); await wait(300);
  t.ok('(setup) Restore is offered', !!$('sRestore'));
  fits('with Restore: ', innerHeight <= 340 ? 60 : 90);

  // Dark Mode: the start cards use the stage colours
  $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change')); await wait(100);
  t.ok('Dark Mode: cards are dark', getComputedStyle(st().querySelector('.s-way')).backgroundColor === 'rgb(27, 28, 33)', getComputedStyle(st().querySelector('.s-way')).backgroundColor);
  $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change'));

  // Get Latest Version reloads and keeps saved data; Reset This Device takes two taps and clears it
  let reloads = 0, went = ''; __dbg.setGoTo(u => { reloads++; went = u; });
  localStorage.setItem('bingo-caller:zzTest', '1'); localStorage.setItem('other-app', '1');
  $('freshBtn').click(); await wait(2500);
  t.ok('Get Latest Version reloads past the cache and keeps saved settings', reloads === 1 && /[?&]fresh=\d+/.test(went) && localStorage.getItem('bingo-caller:zzTest') === '1', went);
  $('wipeBtn').click(); await wait(100);
  t.ok('Reset This Device asks for a second tap first', reloads === 1 && $('wipeBtn').classList.contains('armed') && localStorage.getItem('bingo-caller:zzTest') === '1');
  t.ok('armed, it turns red like New Game', getComputedStyle($('wipeBtn')).backgroundColor !== getComputedStyle($('freshBtn')).backgroundColor && getComputedStyle($('wipeBtn')).color === 'rgb(255, 255, 255)', getComputedStyle($('wipeBtn')).backgroundColor);
  $('wipeBtn').click(); await wait(2500);
  t.ok('the second tap clears only this page\'s saved data, then reloads', reloads === 2 && localStorage.getItem('bingo-caller:zzTest') === null &&
    !Object.keys(localStorage).some(k => /^bingo-(caller|player):/.test(k)) && localStorage.getItem('other-app') === '1');
  localStorage.removeItem('other-app');
  // leave the start screen showing for screenshots
  setInfo(false, true); renderStage(); await wait(100);
}
