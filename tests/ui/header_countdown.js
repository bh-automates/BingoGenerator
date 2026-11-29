// Phones on their side: the countdown stays in the left column with short words under its bar,
// Call Next stays on one line, and the header's title, subtitle, pills and buttons share one centre
// line without running into each other. Laptops and TVs: the pills never touch the header's line.
// (Real page heights: each size is the window, 143 px taller than the page.)
// sizes: 568x463 640x503 667x518 740x503 844x533 932x573 844x676 1280x720 1366x793 1440x943 1536x860 1600x1043 1920x1223
// budget: 9000
async function test(t) {
  await setup(); await present();
  const R = el => el.getBoundingClientRect(), mid = r => (r.top + r.bottom) / 2, sz = innerWidth + 'x' + innerHeight;
  const top = document.querySelector('.stage .s-top'), tr = R(top), border = parseFloat(getComputedStyle(top).borderBottomWidth);
  const h1 = R(top.querySelector('h1')), sub = R(top.querySelector('.ttl span')), tools = R(top.querySelector('.s-tools'));
  const pills = [...top.querySelectorAll('.s-hcount .pill')].filter(p => p.offsetWidth).map(R);
  const phone = innerHeight <= 520;
  if (innerWidth > innerHeight) {
    const segs = [...document.querySelectorAll('.s-seg button')];
    t.ok('all four tab names show in full', segs.length === 4 && segs.every(b => b.scrollWidth <= b.clientWidth + 1), sz + ' ' + segs.map(b => b.scrollWidth + '/' + b.clientWidth).join(' '));
  }
  if (phone) {
    const c = mid(tools);
    t.ok('title, subtitle and pills sit on the buttons\' centre line',
      [h1, sub, ...pills].every(r => Math.abs(mid(r) - c) <= 1.5), sz + ' buttons ' + c + ' title ' + mid(h1) + ' sub ' + mid(sub) + ' pills ' + pills.map(mid).join(','));
    t.ok('the title and subtitle don\'t run into each other', h1.right + 4 <= sub.left, sz + ' ' + h1.right + ' / ' + sub.left);
    t.ok('the pills stop before the buttons', pills.every(p => p.right + 6 <= tools.left), sz + ' ' + pills.map(p => p.right).join(',') + ' / ' + tools.left);
    // A longer title (Thanksgiving) with the widest pills: nothing runs under the next thing
    window.__dbg.G.title = 'Thanksgiving'; $('sNext').click(); await wait(100);
    const fs0 = getComputedStyle(top.querySelector('h1')).fontSize;
    callFirst(30); await wait(100);   // lots of calls: full count pill and a bingo pill
    const h1b = R(top.querySelector('h1')), subb = R(top.querySelector('.ttl span')), pb = [...top.querySelectorAll('.s-hcount .pill')].filter(p => p.offsetWidth).map(R);
    t.ok('a long title shrinks so title, subtitle, pills and buttons never overlap',
      top.querySelector('h1').textContent === 'Thanksgiving' && pb.length === 2 && h1b.right + 4 <= subb.left && subb.right + 4 <= pb[0].left && pb.every(p => p.right + 6 <= R(top.querySelector('.s-tools')).left),
      sz + ' title ' + h1b.right + ' sub ' + subb.left + '-' + subb.right + ' pills ' + pb.map(p => p.left + '-' + p.right).join(',') + ' buttons ' + R(top.querySelector('.s-tools')).left);
    t.ok('the title keeps its size as the pills grow during the game', getComputedStyle(top.querySelector('h1')).fontSize === fs0, fs0 + ' -> ' + getComputedStyle(top.querySelector('h1')).fontSize);
    // Auto-Call running, then paused
    $('secs').value = 15; $('secs').dispatchEvent(new Event('input'));
    $('auto').checked = true; $('auto').dispatchEvent(new Event('change')); await wait(300);
    const side = R(document.querySelector('.s-side')), cd = $('sCd'), tx = cd.querySelector('.cdText'), track = cd.querySelector('.track');
    const ok = () => R(cd).right <= side.left - 4 && R(tx).right <= side.left - 4 && R(cd).left >= R($('sUndo')).right;
    t.ok('the countdown stays inside the left column', ok(), sz + ' countdown ' + R(cd).left + '-' + R(cd).right + ' text ' + R(tx).right + ' panel ' + side.left);
    t.ok('the words sit under the bar, in short form', R(tx).top >= R(track).bottom - 1 && (innerWidth <= 600 ? /^\d+s$/ : /^Next in \d+s$/).test(tx.textContent) && tx.scrollWidth <= tx.clientWidth + 1, sz + ' "' + tx.textContent + '"');
    t.ok('Call Next stays on one line and on screen', R($('sNext')).left >= 0 && $('sNextL').getBoundingClientRect().height < 26, sz + ' left ' + R($('sNext')).left + ' label h ' + $('sNextL').getBoundingClientRect().height);
    $('sPause').click(); await wait(100);
    t.ok('paused, it just says Paused, still inside the column', tx.textContent === 'Paused' && ok(), sz + ' "' + tx.textContent + '"');
    $('sPause').click(); $('auto').checked = false; $('auto').dispatchEvent(new Event('change'));
  } else {
    const inner = tr.bottom - border;
    t.ok('the pills keep clear of the header\'s line', pills.every(p => p.bottom <= inner - 8), sz + ' pills ' + pills.map(p => p.bottom).join(',') + ' line ' + inner);
    t.ok('the title keeps clear of the top', h1.top >= tr.top + 6, sz + ' ' + h1.top);
    const want = Math.min(130, Math.max(72, innerHeight * 0.12));
    t.ok('the header only grows when it must', tr.height <= Math.max(want, top.querySelector('.words').offsetHeight + 20 + border) + 1, sz + ' ' + tr.height + ' vs ' + want);
    $('secs').value = 15; $('secs').dispatchEvent(new Event('input'));
    $('auto').checked = true; $('auto').dispatchEvent(new Event('change')); await wait(300);
    t.ok('the full countdown wording is kept on big screens', /^Next call in \d+s$/.test($('sCd').querySelector('.cdText').textContent), $('sCd').querySelector('.cdText').textContent);
    $('auto').checked = false; $('auto').dispatchEvent(new Event('change'));
  }
}
