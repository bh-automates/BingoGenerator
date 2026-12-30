// Phones: finger-sized tabs and buttons, a bingo banner that stays off the picture, and a focus
// ring on every tab.
// - Upright: the tabs, the eye and the top buttons are at least 44px. On its side, where height is
//   short, the tabs and eye are 36px (38 would flip the 75-ball board's layout: see board_fit) and
//   the top buttons 44px.
// - Every tab's name fits, down to a 320px-wide phone ("Winners" used to be cut off).
// - With Bingo Pop-Up off, the bingo banner shows inside the top bar: clear of the picture just
//   called, clear of the top buttons, and clear of Controls when it is open.
// - The selected tab shows a focus ring like the others (its own shadow used to replace it).
// sizes: 390x844 320x568 844x390 932x320
async function test(t) {
  await setup(); $('chime').checked = true;
  await present();
  document.head.insertAdjacentHTML('beforeend', '<style>*,*::before,*::after{transition:none!important;animation:none!important}</style>');
  const upright = innerHeight > innerWidth;
  const box = el => el.getBoundingClientRect();
  const size = el => Math.round(box(el).width) + 'x' + Math.round(box(el).height);
  for (let i = 0; i < 5; i++) $('sNext').click();
  $('sViewBoard').click(); await wait(100);

  const tabs = [...document.querySelectorAll('.s-seg button')], eye = $('sEye'), top = [$('sCtl'), $('sFull')];
  const need = upright ? 44 : 36;
  t.ok('tabs are at least ' + need + 'px tall', tabs.every(b => box(b).height >= need - 0.5), tabs.map(size).join(' '));
  t.ok('the eye is at least ' + need + 'px', box(eye).width >= need - 0.5 && box(eye).height >= need - 0.5, size(eye));
  t.ok('Controls and Full Screen are at least 44px', top.every(b => box(b).width >= 43.5 && box(b).height >= 43.5), top.map(size).join(' '));
  t.ok('every tab name fits', tabs.every(b => b.scrollWidth <= b.clientWidth), tabs.map(b => b.textContent + ' ' + b.scrollWidth + '/' + b.clientWidth).join(' '));
  const panel = document.querySelector('.s-status');
  t.ok('the board still fits under the taller tabs', panel.scrollHeight <= panel.clientHeight + 1 && !panel.classList.contains('scroll'), panel.scrollHeight + ' in ' + panel.clientHeight);

  // the selected tab's focus ring
  $('sViewBoard').focus();
  if ($('sViewBoard').matches(':focus-visible')) {
    const sh = getComputedStyle($('sViewBoard')).boxShadow;
    t.ok('the selected tab shows a focus ring', /inset/.test(sh) && /2\.5px/.test(sh), sh);
  } else t.ok('the selected tab can take keyboard focus', false, 'focus() did not show as keyboard focus in this browser');
  $('sNext').focus();

  // the bingo banner, with Bingo Pop-Up off
  $('sBingoPop').checked = false; $('sBingoPop').dispatchEvent(new Event('change'));
  for (let i = 0; i < 70 && !$('toast').classList.contains('show'); i++) { $('sNext').click(); await wait(10); }
  await wait(60);
  const b = box($('toast')), bar = box($('sTop')), pic = box($('sNow')), tools = box(document.querySelector('.s-tools'));
  const where = 'banner ' + [b.left, b.top, b.right, b.bottom].map(Math.round).join(',') + ' bar bottom ' + Math.round(bar.bottom) + ' picture top ' + Math.round(pic.top) + ' buttons left ' + Math.round(tools.left);
  t.ok('a bingo shows the banner', $('toast').classList.contains('show') && b.width > 100, where);
  t.ok('the banner sits inside the top bar', b.top >= bar.top && b.bottom <= bar.bottom + 0.5 && b.left >= 0, where);
  t.ok('the banner is clear of the picture just called', b.bottom <= pic.top + 0.5, where);
  t.ok('the banner stops short of the top buttons', b.right <= tools.left - 4, where);
  const op = getComputedStyle($('toast')).backgroundColor;
  t.ok('the banner is solid, so the title does not show through', !/rgba|\/ 0?\.\d+\)/.test(op), op);
  $('sCtl').click(); await wait(80);
  t.ok('the banner is clear of Controls when it is open', !$('sDrawer').hidden && b.bottom <= box($('sDrawer')).top + 0.5, Math.round(b.bottom) + ' / ' + Math.round(box($('sDrawer')).top));
  $('sCtl').click();
}
