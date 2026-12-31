// Installable app: register the offline worker and show "Install app" when the browser offers it.
// ---------- Player cards ----------
// A player link is this page + ?play=<set id>&win=line,corners,cover. The player picks a card
// number (the same cards as the printed ones), taps pictures as they're called, and sees BINGO.
const WIN_KEYS = Object.fromEntries(WINS.map(w => [w.id, w.key]));
function playerBase() {
  if (/^https?:$/.test(location.protocol)) return location.origin + location.pathname;
  const m = /github\.com\/([^/]+)\/([^/?#]+)/.exec((DATA.source || {}).repo || '');   // opened from a file: use GitHub Pages
  return m ? 'https://' + m[1].toLowerCase() + '.github.io/' + m[2] + '/' : '';
}
function playerLink() {
  const base = playerBase(); if (!base || !G) return '';
  const win = WIN_IDS.filter(id => $(id).checked).map(id => WIN_KEYS[id]).join(',') || 'line';
  return base + '?play=' + encodeURIComponent(G.id) + '&win=' + win;
}
function renderPlayerQr() {
  const link = playerLink(), builtIn = G && !/\(opened\)$/.test(G.label || '');
  $('plQr').innerHTML = link && builtIn ? QR.svg(link) : '';
  $('plQr').hidden = !(link && builtIn);
  ['plBig', 'plCopy', 'plShare'].forEach(id => { $(id).disabled = !(link && builtIn); });
  $('plShare').hidden = !navigator.share;
  if (!builtIn) $('plNote').textContent = 'Player links only work for sets built into this page, not ones opened from a file.';
  else if (!link) $('plNote').textContent = 'Player links need the online caller (GitHub Pages).';
}
function showQrBig(open, what) {
  $('qrBig').hidden = !open; if (!open) return;
  const app = what === 'app';
  $('qrBigCode').innerHTML = QR.svg(app ? appLink() : playerLink());
  $('qrBigT').textContent = app ? 'Picture Bingo' : G.title + ' ' + G.subtitle;
  $('qrBigP').textContent = app ? 'Scan to get this bingo for your own party' : 'Scan to get a bingo card on your phone';
  $('qrBigSub').textContent = app ? 'Every game and its printable cards · free'
    : 'Cards 1–' + G.cards.length + ' · use your printed card number, or pick one at random';
  $('qrBigX').focus();
}
$('plBig').onclick = () => showQrBig(true);
