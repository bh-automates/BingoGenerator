// Auto-call runs only while "Auto-call" is ticked AND Pause is off.
// Each call schedules the next, so the countdown knows exactly when it's due.
let paused = false, nextAt = 0, period = 0;
function runTimer() {
  clearTimeout(timer); timer = null; nextAt = 0;
  if ($('auto').checked && !paused) {
    period = $('secs').value * 1000; nextAt = Date.now() + period;
    timer = setTimeout(() => { next(); if (called.length < ALL.length) runTimer(); else stopAuto(); }, period);
  }
  drawCountdown(); updateWakeLock();
}
const SHORT_LAND = matchMedia('(orientation:landscape) and (max-height:520px)');
const TINY_LAND = matchMedia('(orientation:landscape) and (max-height:520px) and (max-width:600px)');
SHORT_LAND.addEventListener('change', () => drawCountdown()); TINY_LAND.addEventListener('change', () => drawCountdown());
function drawCountdown() {
  const on = $('auto').checked;
  ['sCd'].forEach(id => {
    const el = $(id); el.hidden = !on; if (!on) return;
    el.classList.toggle('paused', paused);
    const left = nextAt ? Math.max(0, nextAt - Date.now()) : 0;
    el.querySelector('.fill').style.width = paused ? '100%' : (100 - left / period * 100) + '%';
    const short = SHORT_LAND.matches;   // a phone on its side: the words sit under the bar, so keep them short
    const tiny = short && TINY_LAND.matches && $('stage').classList.contains('status-on');   // the smallest phones: just the seconds under the bar
    el.querySelector('.cdText').textContent = paused ? (short ? 'Paused' : 'Auto-Call Paused') : (tiny ? '' : short ? 'Next in ' : 'Next call in ') + Math.ceil(left / 1000) + 's';
  });
  $('sPause').hidden = !on; $('sNext').classList.toggle('autoon', on);
  if (on && !paused && nextAt) requestAnimationFrame(drawCountdown);
}
function setPaused(p) {
  paused = p;
  ['sPause'].forEach(id => { $(id).classList.toggle('on', p); $(id).setAttribute('aria-pressed', p); $(id).innerHTML = ic(p ? 'play' : 'pause');
    $(id).setAttribute('aria-label', p ? 'Resume Auto-Call' : 'Pause Auto-Call'); });
  runTimer();
}
// Keep the screen awake while presenting or auto-calling: browsers pause a page once the
// screen goes dark, so calls can't continue with the screen off.
let wakeLock = null;
async function updateWakeLock() {
  const want = !!document.fullscreenElement || ($('auto').checked && !paused) || document.body.classList.contains('player');
  try {
    if (want && !wakeLock && document.visibilityState === 'visible' && navigator.wakeLock) {
      wakeLock = await navigator.wakeLock.request('screen');
      wakeLock.addEventListener('release', () => { wakeLock = null; });
    } else if (!want && wakeLock) { const w = wakeLock; wakeLock = null; await w.release(); }
  } catch (e) { wakeLock = null; }
}
let lastVisChange = 0;
document.addEventListener('visibilitychange', () => {
  lastVisChange = Date.now();
  if (document.visibilityState === 'visible') recheckSaved();
  if (document.visibilityState === 'visible' && PL && playerFreshIfOld()) renderPlayer(false);
  if (document.visibilityState === 'visible') { updateWakeLock(); if ($('auto').checked && !paused && nextAt && Date.now() >= nextAt) runTimer(); }
});
function stopAuto() { $('auto').checked = false; runTimer(); }
$('sPause').onclick = () => setPaused(!paused);
$('auto').onchange = () => { if ($('auto').checked && !paused) next(); runTimer(); };
function showSecs() {
  const v = $('secs').value;
  $('secsv').textContent = v + 's';
  $('secsChip').firstChild.textContent = 'Every ' + v + 's';
  $('qsecs').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === String(v)));
}
$('secs').oninput = () => { showSecs(); runTimer(); };
$('secsChip').onclick = () => { const open = $('secsPick').hidden; $('secsPick').hidden = !open; $('secsChip').setAttribute('aria-expanded', open); };
$('qsecs').onclick = e => { const b = e.target.closest('button[data-s]'); if (!b) return; $('secs').value = b.dataset.s; showSecs(); runTimer(); };
showSecs();
