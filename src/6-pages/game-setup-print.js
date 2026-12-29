// Print links: next to the page when it sits inside the repo (GitHub Pages, a
// downloaded copy); otherwise (shared link, artifact) the file on GitHub.
function fileHref(path) {
  const src = DATA.source || {}, host = location.hostname || '';
  const inRepo = location.protocol === 'file:' || host.endsWith('github.io') || host === 'localhost' || host === '127.0.0.1';
  if (inRepo || !src.repo) {
    const dir = (DATA.page_dir || '').split('/').filter(Boolean);
    return '../'.repeat(dir.length) + path;
  }
  return src.repo + '/raw/main/' + path.split('/').map(encodeURIComponent).join('/');
}
function showPrint() {
  const f = G.files || {}, src = DATA.source || {}, sheets = Math.ceil(G.cards.length / 2);
  const items = [];
  if (f.cards) items.push('<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.cards)) + '">' + ic('printer') + '<span>Bingo Cards (PDF)<small>' + G.cards.length + ' cards · ' + sheets + ' sheets</small></span></a>');
  if (f.legend) items.push('<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.legend)) + '">' + ic('printer') + '<span>Caller Sheets (PDF)<small>Master sheet + calling cards</small></span></a>');
  $('noPrint').hidden = !!items.length;
  $('printBtns').innerHTML = items.join('');
  const fl = $('folderLink');
  if (f.folder && src.repo) { fl.href = src.repo + '/tree/main/' + f.folder.split('/').map(encodeURIComponent).join('/'); fl.hidden = false; }
  else fl.hidden = true;
}

