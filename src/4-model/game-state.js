let G = null, T = null, letterOf = {}, ALL = [], called = [], sceneIx = 0, timer = null, armed = null;
const KEY = () => G.id + ':' + ALL.length + ':' + G.cards.length;   // the tail of this game's rows in SAVED
let factRound = 0;   // which fun fact each picture shows; moves on with every New game
// A saved game with no calls for STALE_MS (or saved before games carried a time) is from an earlier
// party: the caller opens on a new game, and the old one waits under KEY():prev with a Restore
// button on the start screen until the first call. Player cards clear their old marks the same way.
const STALE_MS = 6 * 3600 * 1000;
const KEEP_PREV = 3;   // the old game stays restorable until the new one has this many calls (a reflex tap + Undo is no loss)
let savedAt = 0, restoreGame = null, autoPick = false;
const isOld = at => !(at > Date.now() - STALE_MS);
const save = () => {
  savedAt = Date.now();
  store.set('game', {called, scene: sceneIx, round: factRound, at: savedAt}, KEY());
  if (called.length && DATA.library) store.set('last', G.id);   // a game being played is the one to reopen
  if (called.length >= KEEP_PREV && restoreGame) { restoreGame = null; store.del('gamePrev', KEY() + ':prev'); }   // the new game is under way
};
function freshIfOld() {
  if (document.body.classList.contains('player') || !called.length || !isOld(savedAt)) return false;
  restoreGame = {called: called.slice(), scene: sceneIx, round: factRound, at: savedAt};
  store.set('gamePrev', restoreGame, KEY() + ':prev');
  stopAuto(); called = []; prevWinners = new Set();
  sceneIx = (sceneIx + 1) % Math.max(1, T.scenes.length); factRound++; save();
  return true;
}
// A tab coming back into view: if another tab or window saved this game since, take that game
// (never set it aside from this tab's stale copy); otherwise set this tab's game aside if it's old.
function recheckSaved() {
  if (!G || document.body.classList.contains('player')) return;
  if ((store.get('game', KEY()).at || 0) > savedAt) { load(G); return; }
  if (freshIfOld()) { $('toast').classList.remove('show'); setClearAsk(false); showScene(); render(false); }
}
function restoreLast() {
  if (!restoreGame) return;
  const r = restoreGame; restoreGame = null; store.del('gamePrev', KEY() + ':prev');
  called = r.called.filter(n => letterOf[n]); sceneIx = r.scene || 0; factRound = r.round || 0;
  prevWinners = new Set(); save(); showScene(); render(false);
  flash('Last Game Restored · ' + called.length + ' called');
}
function rand(n) { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; }

