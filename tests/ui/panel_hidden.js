// The eye hides the tabs panel completely: only the eye stays (top-right), and the picture, name and
// fact centre on the screen. Upright phones get a bigger picture with the recent calls in a row
// under the fact. Window sizes are ~143 px taller than the page (see bingo-dev's Tests notes):
// these are real 1600x900 and 1920x1080 screens, a phone on its side (844x390) and upright (390x844).
// sizes: 1600x1043 1920x1223 844x533 390x987
async function test(t) {
  await setup();
  for (let i = 0; i < 6; i++) { $('sNext').click(); await wait(60); }
  if (!$('stage').classList.contains('status-on')) $('sEye').click();
  await wait(100);
  const R = el => el.getBoundingClientRect(), halo = () => document.querySelector('#sNow .s-halo');
  const land = innerWidth > innerHeight, before = R(halo()).width;
  $('sEye').click(); await wait(150);
  const h = R(halo()), r = R($('sRecent')), eye = R($('sEye')), nm = R(document.querySelector('#sNow .s-call')), bar = R($('sNext'));
  const f = document.querySelector('#sNow .s-fact'), fr = f && R(f);
  t.ok('only the eye is left of the panel', !$('stage').classList.contains('status-on') && visible($('sEye')) && !visible(document.querySelector('.s-seg')) && !visible($('sStatus')));
  const fb = [$('sFull'), $('sCtl')].find(x => x.offsetWidth).getBoundingClientRect(), hb = $('sTop').getBoundingClientRect().bottom;
  t.ok('the eye lines up under the last top-bar button (right edges match, a small gap below the header)', Math.abs(eye.right - fb.right) <= 1 && eye.top - hb >= 8 && eye.top - hb <= 18, [eye.right, fb.right, eye.top, hb].map(Math.round).join());
  t.ok('the eye sits top-right, on screen, clear of everything', inView($('sEye')) && eye.left > innerWidth * 0.7 && eye.top < h.top + h.height / 2 && overlaps(['sEye', 'sRecent']) === 0 && !(eye.right > h.left && eye.left < h.right && eye.bottom > h.top && eye.top < h.bottom));
  t.ok('the picture and name are centred on the screen', Math.abs((h.left + h.right) / 2 - innerWidth / 2) < innerWidth * 0.04 && Math.abs((nm.left + nm.right) / 2 - innerWidth / 2) < innerWidth * 0.04, [h.left, h.right, nm.left, nm.right, innerWidth].map(Math.round).join());
  t.ok('the fun fact keeps its width', !fr || fr.width <= 905);
  t.ok('picture, name and fact stack above Call Next', h.bottom <= nm.top + 2 && (!fr || fr.bottom <= bar.top + 1));
  if (land) t.ok('recent calls sit just right of the picture', r.left >= h.right && r.left - h.right < 40 && r.top >= h.top - 2 && r.bottom <= h.bottom + 2, [h.right, r.left, h.top, r.top, r.bottom, h.bottom].map(Math.round).join());
  else {
    t.ok('upright phone: the picture grows', h.width > before + 20, before + ' -> ' + h.width);
    t.ok('upright phone: recent calls are a row under the fact, above Call Next', r.width > r.height * 2 && (!fr || r.top >= fr.bottom) && r.bottom <= bar.top);
  }
  $('sEye').click(); await wait(150);
  t.ok('the eye brings the panel back in place', $('stage').classList.contains('status-on') && visible($('sStatus')) && Math.abs(R(halo()).width - before) < 2 && $('sRecent').style.marginLeft === '');
}
