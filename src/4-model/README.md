# 4-model

The game itself: what has been called, who has bingo, what is saved. Screens read these.

- Reads: the tables in `3-tables/` and saved data through `store` (`7-shell/store.js`).
- Writes: `G` (the game), `T` (its pictures), `called`, winners, the player's marks.
- Checked by: `patterns`, `card_check`, `new_game`, `old_game`, `player`, `saved_damaged`.

| File | Holds |
| --- | --- |
| `game-state.js` | The game's variables (`G`, `T`, `called` ...), `save()`, setting an old game aside, Restore. The test hook in `tests/run_ui.py` goes in after this file's first line |
| `theme-art.js` | `artKey()` (must match `art_key()` in `engine/caller.py`) and a game's pictures |
| `load-game.js` | `load()`: open a game, set its colours, read its saved calls |
| `calls.js` | `render()`, `toggleCall()`, `next()` |
| `new-game.js` | New Game (two taps) and Clear the Boards? |
| `wins.js` | `LINES`, `evalCard()`, `updateWinners()`, `winLog()` |
| `player-state.js` | The player's cards and `playerEval()` |
| `player-marks.js` | Saving marks, choosing and dropping a card |
