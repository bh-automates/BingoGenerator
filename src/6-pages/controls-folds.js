// Collapsible sections: the triangle hides/shows a section; state remembered.
const SECTIONS = {call: () => [$('callBody')], game: () => [$('gameBody')]};
const collapsed = store.get('collapsed');
function applySection(key) {
  const shut = !!collapsed[key];
  document.querySelectorAll('.tog[data-sec="' + key + '"]').forEach(b => b.setAttribute('aria-expanded', !shut));
  SECTIONS[key]().forEach(el => { el.hidden = shut; });
}
document.querySelectorAll('.tog[data-sec]').forEach(b => b.onclick = () => {
  const k = b.dataset.sec;
  collapsed[k] = !collapsed[k]; store.set('collapsed', collapsed); applySection(k);
});
Object.keys(SECTIONS).forEach(applySection);


