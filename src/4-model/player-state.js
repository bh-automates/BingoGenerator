// The player's own screen. One card, or two side by side on a phone held sideways (upright, tabs
// switch between them). PL.slots[k] = {no, marks:Set, at, won}; PL.cur = the card shown upright.
let PL = null;
const pKey = no => G.id + ':' + no;        // the tail of a card's row in SAVED ('marks')
const SLOT_KEY = ['card', 'card2'];       // the SAVED rows for the player's first and second card
const sideways = () => matchMedia('(orientation:landscape)').matches;
function playerEval(card, marks, wins) {
  const hit = card.map((n, i) => n === null || marks.has(i)), full = cells => cells.every(i => hit[i]);
  const met = [], winCells = new Set();
  if (wins.includes(LINE.key)) { const ls = LINES.filter(full); if (ls.length) { met.push(ls.length > 1 ? ls.length + ' lines' : LINE.says); ls.flat().forEach(i => winCells.add(i)); } }
  SHAPES.forEach(([, key, name, cells]) => { if (wins.includes(key) && full(cells)) { met.push(name); cells.forEach(i => winCells.add(i)); } });
  return {met, winCells};
}
