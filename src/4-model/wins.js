// card checker. Win conditions (any combination):
//   Line         - any of the 12 lines: 5 rows, 5 columns, 2 diagonals
//   Four Corners - squares 0, 4, 20, 24
//   Cover All    - all 25 squares
// FREE (null) always counts as marked.
const LINES = [];
for (let i = 0; i < 5; i++) { LINES.push([0,1,2,3,4].map(c => i * 5 + c)); LINES.push([0,1,2,3,4].map(r => r * 5 + i)); }
LINES.push([0,6,12,18,24]); LINES.push([4,8,12,16,20]);
// Everything else about a pattern comes from its row in WINS (the WIN_PATTERNS table in caller.py).
// Shape patterns (every pattern but Line): [checkbox id, link key, name in messages, cells]
const SHAPES = WINS.filter(w => !w.any_line).map(w => [w.id, w.key, w.says, w.cells]);
const LINE = WINS.find(w => w.any_line);   // the one pattern with many ways to win: any of LINES
const WIN_IDS = WINS.map(w => w.id);
const savedWins = store.get('wins');
WIN_IDS.forEach(id => { $(id).checked = !!savedWins[id]; $(id).onchange = () => { store.set('wins', Object.fromEntries(WIN_IDS.map(k => [k, $(k).checked]))); updateWinners(false); renderPlayerQr(); renderStage(); }; });
// Does a card win under the ticked conditions? Returns what it met and which squares.
function evalCard(card, calledSet) {
  const cs = calledSet || new Set(called);
  const hit = card.map(n => n === null || cs.has(n));
  const full = cells => cells.every(i => hit[i]);
  const met = [], winCells = new Set();
  if ($(LINE.id).checked) {
    const lines = LINES.filter(full);
    if (lines.length) { met.push(lines.length > 1 ? lines.length + ' lines' : LINE.says); lines.flat().forEach(i => winCells.add(i)); }
  }
  SHAPES.forEach(([id, , name, cells]) => { if ($(id).checked && full(cells)) { met.push(name); cells.forEach(i => winCells.add(i)); } });
  return {hit, met, winCells};
}

// Which cards have bingo after each call; new winners get the chime and the bingo moment.
// Callers redraw the screen afterwards (renderStage), which draws the tabs panel once.
let prevWinners = new Set();
function updateWinners(flashNew) {
  if (!G) return;
  const winners = new Set(), cs = new Set(called);
  G.cards.forEach((card, i) => { if (evalCard(card, cs).met.length > 0) winners.add(i + 1); });
  const fresh = [...winners].filter(no => !prevWinners.has(no));
  prevWinners = winners;
  if (flashNew && fresh.length) announceWinners(fresh);
}
// Winners log: for each card, the call number on which it FIRST won (under the ticked
// conditions). Worked out from the call order, so it stays right after undo or changes.
function winLog() {
  const at = {}; called.forEach((n, i) => at[n] = i + 1);          // picture -> call number
  const pats = [];
  WINS.forEach(w => {
    if (!$(w.id).checked) return;
    if (w.any_line) LINES.forEach(l => pats.push([w.name, l])); else pats.push([w.name, w.cells]);
  });
  const out = [];
  G.cards.forEach((card, i) => {
    const when = cells => Math.max(0, ...cells.map(c => card[c] === null ? 0 : (at[card[c]] || Infinity)));
    let best = Infinity, names = [];
    pats.forEach(([name, cells]) => {
      const w = when(cells);
      if (w < best) { best = w; names = [name]; } else if (w === best && w !== Infinity && !names.includes(name)) names.push(name);
    });
    if (best !== Infinity) out.push({no: i + 1, call: best, met: names});
  });
  return out.sort((a, b) => a.call - b.call || a.no - b.no);
}

