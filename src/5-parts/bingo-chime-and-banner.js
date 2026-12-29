// New winner: a short two-note chime and a banner (optional).
let actx = null;
function chime() {
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    if (actx.state === 'suspended') actx.resume();
    [[784, 0], [1047, 0.16]].forEach(([f, t]) => {
      const o = actx.createOscillator(), g = actx.createGain(), at = actx.currentTime + t;
      o.type = 'sine'; o.frequency.value = f; o.connect(g); g.connect(actx.destination);
      g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(0.18, at + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, at + 0.45);
      o.start(at); o.stop(at + 0.5);
    });
  } catch (e) {}
}
let toastTimer = null;
function toast(html) {
  $('toast').innerHTML = html; $('toast').classList.add('show');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => $('toast').classList.remove('show'), 6000);
}
function announceWinners(nos) {
  if (!$('chime').checked) return;
  const log = winLog(), info = no => (log.find(w => w.no === no) || {met: []}).met.join(' + ');
  const txt = nos.length === 1 ? 'BINGO! Card ' + nos[0] + ' — ' + esc(info(nos[0]))
                               : 'BINGO! Cards ' + nos.join(', ') + ' (tie)';
  if (!$('stage').hidden && $('sBingoPop').checked) showBingoMoment(nos);   // presenter: the big bingo moment (can be turned off)
  else toast(ic('trophy') + '<span>' + txt + '</span>');
  chime();
}
$('chime').checked = store.get('chime');
$('chime').onchange = () => store.set('chime', $('chime').checked);
// Fun facts show under the picture name, and are never read aloud.
$('showFacts').checked = store.get('facts');
$('showFacts').onchange = () => { store.set('facts', $('showFacts').checked); renderStage(); };

