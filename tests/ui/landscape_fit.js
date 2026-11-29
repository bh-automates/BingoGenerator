// Phone on its side without full screen (the browser bar takes height): the picture shrinks so the
// name and the fun fact never run into Call Next, and the recent-calls column shrinks with it.
// Window sizes are ~143 px taller than the page the test sees (see bingo-dev's Tests notes), so these
// test real page heights of about 300, 320, 340, 360 and 390 px.
// sizes: 740x443 844x463 844x483 932x503 844x533
async function test(t) {
  await setup();
  const check = async label => {
    const f = document.querySelector('#sNow .s-fact'), h = document.querySelector('#sNow .s-halo'), c = document.querySelector('#sNow .s-call');
    const hr = h.getBoundingClientRect(), cr = c.getBoundingClientRect(), br = $('sNext').getBoundingClientRect();
    const fb = f ? f.getBoundingClientRect().bottom : cr.bottom, rr = $('sRecent').getBoundingClientRect(), top = $('sTop').getBoundingClientRect().bottom;
    t.ok(label + ': picture, name and fact stack above Call Next (' + innerHeight + 'px tall)', hr.top >= top && hr.bottom <= cr.top + 2 && cr.height > 20 && fb <= br.top + 1,
      [hr.top, hr.bottom, cr.top, cr.bottom, fb, br.top].map(Math.round).join());
    t.ok(label + ': recent calls stay below the top bar, beside the picture', rr.top >= top + 2 && rr.height <= hr.height + 2, [rr.top, top, rr.height, hr.height].map(Math.round).join());
  };
  for (let i = 0; i < 6; i++) { $('sNext').click(); await wait(60); } await wait(200);
  await check('fun facts on');
  const s0 = document.querySelector('#sNow .s-halo').getBoundingClientRect().height;
  $('sNext').click(); await wait(200);
  t.ok('the picture keeps its size from call to call', Math.abs(document.querySelector('#sNow .s-halo').getBoundingClientRect().height - s0) < 1);
  $('showFacts').click(); await wait(200);
  await check('fun facts off');
  $('showFacts').click();
}
