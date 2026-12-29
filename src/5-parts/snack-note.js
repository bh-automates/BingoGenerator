// 2. "Called B Bells" note for a few seconds after each call (Undo is a button next to Pause)
let snackTimer = null;
function snack(html) { $('snackText').innerHTML = html; $('snack').classList.add('show'); clearTimeout(snackTimer); snackTimer = setTimeout(hideSnack, 4500); }
function hideSnack() { $('snack').classList.remove('show'); }
