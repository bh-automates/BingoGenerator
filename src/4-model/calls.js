function render(announce) {
  const last = called[called.length - 1];
  if (last && announce) {
    say(letterOf[last], last);
    $('live').textContent = letterOf[last] + ', ' + last + '. ' + called.length + ' of ' + ALL.length + ' called.';
  }
  document.title = last ? letterOf[last] + ' · ' + last + ' — ' + G.title + ' ' + G.subtitle : G.title + ' ' + G.subtitle + ' — Caller';
  $('sUndo').disabled = $('undo').disabled = !called.length;
  updateWinners(announce);
  renderStage();
}
// Mark or unmark a picture by hand (Master tab).
function toggleCall(n) { called.includes(n) ? called.splice(called.indexOf(n), 1) : called.push(n); save(); render(false); }

function next() {
  const left = ALL.filter(n => !called.includes(n));
  if (!left.length) { stopAuto(); return; }
  called.push(left[rand(left.length)]); save(); render(true);
}
