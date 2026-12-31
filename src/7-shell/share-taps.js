$('dQr').onclick = () => { setDrawer(false); showQrBig(true); };
$('plQr').onclick = () => showQrBig(true);
$('plQr').onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showQrBig(true); } };
$('qrBigX').onclick = () => showQrBig(false);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('qrBig').hidden) { e.stopImmediatePropagation(); showQrBig(false); } }, true);
// Copy to the clipboard; the old textarea way when the clipboard API refuses or never answers.
async function copyText(text) {
  try { await Promise.race([navigator.clipboard.writeText(text), new Promise((_, no) => setTimeout(no, 1500))]); return; } catch (e) {}
  const t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (x) {} t.remove();
}
$('plCopy').onclick = async () => {
  await copyText(playerLink());
  $('plCopy').innerHTML = ic('check') + 'Copied'; setTimeout(() => { $('plCopy').innerHTML = ic('copy') + 'Copy Link'; }, 1800);
};
$('gameLink').onclick = async () => {
  await copyText(gameLink());
  const b = $('gameLink'); b.innerHTML = ic('check') + '<span>Copied</span>'; setTimeout(() => { b.innerHTML = ic('copy') + '<span>Copy Link to This Game</span>'; }, 1800);
};
$('appBig').onclick = $('appQr').onclick = () => showQrBig(true, 'app');
$('appQr').onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showQrBig(true, 'app'); } };
$('appCopy').onclick = async () => {
  await copyText(appLink());
  $('appCopy').innerHTML = ic('check') + 'Copied'; setTimeout(() => { $('appCopy').innerHTML = ic('copy') + 'Copy Link'; }, 1800);
};
$('appShare').onclick = () => { try { navigator.share({title: 'Picture Bingo', text: 'Picture bingo for your own party', url: appLink()}).catch(() => {}); } catch (e) {} };
$('plShare').onclick = () => { try { navigator.share({title: G.title + ' ' + G.subtitle, text: 'Join the bingo game', url: playerLink()}).catch(() => {}); } catch (e) {} };

