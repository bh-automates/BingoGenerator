{
  const src = DATA.source || {}, el = $('source');
  let html = DATA.library ? 'Games built into this page' : 'This game is built into this page';
  if (src.repo) html += ' from <a href="' + esc(src.repo) + '" target="_blank" rel="noopener">' + esc(src.repo.replace(/^https?:\/\//, '')) + '</a>';
  if (src.updated) html += ' · library updated <span style="white-space:nowrap">' + esc(src.updated) + '</span>';
  if (src.app) html += ' · app version <b id="appVer" style="white-space:nowrap">' + esc(src.app) + '</b>';
  el.innerHTML = html + '.';
  const repo = src.repo || 'https://github.com/bh-automates/BingoGenerator';
  $('skillZip').href = repo + '/raw/main/skill/picture-bingo-generator.zip';
  $('repoZip').href = repo;
  $('tourLink').href = tourHref(repo, location.protocol, !!DATA.library);
  $('appQr').innerHTML = QR.svg(appLink());
  $('appShare').hidden = !navigator.share;
}
// Share This Bingo: the online caller's own address (the library page on GitHub Pages, every game
// in it), the same from any copy of the page, so whoever scans it gets the bingo for themselves.
function appLink() { return tourHref((DATA.source || {}).repo, 'https:', true).replace(/tour\.html$/, ''); }
// How It Works (tour.html) sits beside the online caller on GitHub Pages: github.com/OWNER/REPO ->
// OWNER.github.io/REPO/tour.html (a user-site repo, OWNER.github.io, is served at its root). A
// downloaded copy opens the tour.html beside it instead, so it works offline: the library page is at
// the repo root, a set's caller.html four folders down (library/<theme>/generations/<set>/).
function tourHref(repo, protocol, library) {
  if (protocol === 'file:') return library ? 'tour.html' : '../../../../tour.html';
  const m = /^https:\/\/github\.com\/([^/]+)\/([^/#?]+)/.exec(repo || '');
  if (!m) return 'https://bh-automates.github.io/BingoGenerator/tour.html';
  return /\.github\.io$/i.test(m[2]) ? 'https://' + m[2].toLowerCase() + '/tour.html'
    : 'https://' + m[1].toLowerCase() + '.github.io/' + m[2] + '/tour.html';
}
