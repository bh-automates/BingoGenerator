// Everything this browser remembers: ONE table, one row per saved thing.
//   name: [storage key, value when nothing is saved, test a saved value must pass]
// A key that ends in ':' is followed by a set or theme id (the "tail" in store.get/set/del).
// With no test, a saved value must be the same kind as the row's default (on/off, number, text,
// list or record). A value that fails - damaged, or left there by something else - reads as the
// default, so bad saved data can never stop the page, and the next save puts a good one over it.
// Old data must keep loading: never rename a key, and keep older shapes passing their test.
const kind = v => v === null ? 'null' : Array.isArray(v) ? 'list' : typeof v;
// a record whose named fields, where it has them, are each of the kind given
const rec = fields => v => kind(v) === 'object' && Object.keys(fields).every(f => v[f] === undefined || kind(v[f]) === fields[f]);
const isText = v => typeof v === 'string';
const GAME_REC = rec({called: 'list', scene: 'number', round: 'number', at: 'number'});
const SAVED = {
  game:       ['bingo-caller:', {}, v => Array.isArray(v) || GAME_REC(v)],   // + KEY(): the calls so far (a bare list is the oldest format)
  gamePrev:   ['bingo-caller:', null, GAME_REC],                               // + KEY():prev: an old game set aside, for Restore
  last:       ['bingo-caller:last', null, isText],                             // the set to reopen
  themeSet:   ['bingo-caller:themeSet:', null, isText],                        // + theme: the set last used in that theme
  voiceV1:    ['bingo-caller:voice', {}, rec({rate: 'number', gap: 'number'})],     // two older versions' voice settings: only their
  voiceV2:    ['bingo-caller:voice2', {}, rec({rate: 'number', gap: 'number'})],    //   speed and pause are read; never written
  voice:      ['bingo-caller:voice3', {}, rec({voice: 'string', rate: 'number', gap: 'number'})],
  view:       ['bingo-caller:stageView', VIEWS[0], v => VIEWS.includes(v)],     // first run: tab 1 (Master), so a new caller sees the game
  viewShown:  ['bingo-caller:stageShow', true],
  bingoPop:   ['bingo-caller:bingoPop', false],
  dark:       ['bingo-caller:stageDark', false],
  showCount:  ['bingo-caller:stageShowCount', true],
  wins:       ['bingo-caller:wins', Object.fromEntries(WINS.filter(w => w.on).map(w => [w.id, true]))],
  chime:      ['bingo-caller:chime', true],
  facts:      ['bingo-caller:facts', true],
  collapsed:  ['bingo-caller:collapsed', {}],
  marks:      ['bingo-player:', null, v => Array.isArray(v) || rec({marks: 'list', at: 'number'})(v)],   // + set id:card number (a bare list is the oldest format)
  card:       ['bingo-player:card:', 0],      // + set id: the player's card number
  card2:      ['bingo-player:card2:', 0],     // + set id: their second card
  playerHead: ['bingo-player:head', true]
};
