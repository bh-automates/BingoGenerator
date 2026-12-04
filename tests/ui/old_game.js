// A saved game with no calls for 6 hours (or saved before games carried a time) opens as a new game,
// with Restore on the start screen until the first call. A recent game still picks up where it was.
// sizes: 390x844 844x390 1600x900 568x300
// budget: 9000
async function test(t) {
  await setup();
  const G = window.__dbg.G, KEY = 'bingo-caller:' + G.id + ':' + boardNames().length + ':' + G.cards.length;
  const H = 3600 * 1000, five = boardNames().slice(0, 5);
  const reload = async v => { if (v) localStorage.setItem(KEY, JSON.stringify(v)); window.__dbg.load(G); await wait(200); };
  callFirst(5);
  const sv = JSON.parse(localStorage.getItem(KEY));
  t.ok('a saved game carries the time', Math.abs(sv.at - Date.now()) < 60000, JSON.stringify(sv.at));
  await reload();
  t.ok('a recent game picks up where it was', count() === 5 && !$('sRestore'));
  await reload({called: five, scene: 0, round: 0, at: Date.now() - 5.9 * H});
  t.ok('5.9 hours without a call still counts as the same game', count() === 5 && !$('sRestore'));
  await reload({called: five, scene: 0, round: 2, at: Date.now() - 7 * H});
  t.ok('7 hours old: opens on a new game', count() === 0);
  const r = $('sRestore');
  const compact = innerHeight <= 520 && innerWidth > innerHeight;   // sideways phone: the button alone
  t.ok('the start screen offers Restore, with the day and how many were called', !!r && visible(r) && (compact ? /Restore Last Game/.test(r.textContent) : /last game \w+/.test(r.parentNode.textContent) && /5 called/.test(r.parentNode.textContent)), r && r.parentNode.textContent);
  t.ok('Restore sits on screen, clear of the call buttons', !!r && inView(r) && overlaps(['sRestore', 'sNext', 'sUndo']) === 0);
  t.ok('the old game is kept until then', JSON.parse(localStorage.getItem(KEY + ':prev') || 'null')?.called?.length === 5);
  t.ok('the new game is saved as empty', JSON.parse(localStorage.getItem(KEY)).called.length === 0 && JSON.parse(localStorage.getItem(KEY)).round === 3);
  await reload();
  t.ok('Restore is still offered after another reload', count() === 0 && !!$('sRestore'));
  $('sRestore').click(); await wait(100);
  t.ok('Restore brings the old game back', count() === 5 && JSON.parse(localStorage.getItem(KEY)).round === 2 && !$('sRestore') && localStorage.getItem(KEY + ':prev') === null, count());
  t.ok('and says so', /Restored/.test($('snackText').textContent), $('snackText').textContent);
  // saved before games carried a time: counts as old
  await reload({called: five, scene: 0, round: 0});
  t.ok('a game saved with no time opens as a new game', count() === 0 && !!$('sRestore') && !/last game \w{3}, /.test($('sRestore').parentNode.textContent), $('sRestore') && $('sRestore').parentNode.textContent);
  $('sNext').click(); await wait(100);
  t.ok('the first call ends the Restore offer', count() === 1 && !$('sRestore') && localStorage.getItem(KEY + ':prev') === null);
  // a tab left open since an earlier party: checked when it's shown again
  const now = Date.now; Date.now = () => now() + 7 * H;
  document.dispatchEvent(new Event('visibilitychange')); await wait(100);
  Date.now = now;
  t.ok('coming back to a tab 7 hours later starts fresh too', count() === 0 && !!$('sRestore'));
  t.ok('Dark Mode is styled', (() => { $('sDark').checked = true; $('sDark').dispatchEvent(new Event('change')); $('sRestore').style.transition = 'none'; const b = getComputedStyle($('sRestore')).backgroundColor; return !/255, 255, 255/.test(b); })(), getComputedStyle($('sRestore')).backgroundColor);
  $('sDark').checked = false; $('sDark').dispatchEvent(new Event('change')); await wait(800);
  t.ok('the start screen text is not pushed under the side panel', !document.querySelector('.s-startw') || document.querySelector('.s-startw').getBoundingClientRect().right <= document.querySelector('.s-side').getBoundingClientRect().left + 1 || innerWidth < innerHeight);
}
