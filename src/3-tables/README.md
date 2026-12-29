# 3-tables

The values the app runs on. A number or word that decides a colour, a label or a limit belongs
in a table here (or in `WIN_PATTERNS` in `engine/caller.py`, which the build copies in as `WINS`).

- Reads: what the build fills in (`__DATA__`, `__ICONS__`, `__WINS__`, `__QR__`).
- Writes: constants the rest of the script reads.
- Checked by: `patterns` (WINS), `saved_damaged` (SAVED), `readable` (colours), `voices`.

| File | Holds |
| --- | --- |
| `built-in-data.js` | What the build fills in: the QR code maker, `DATA` (games and pictures), `IC` icons; also the helpers `$` and `ic` |
| `wins-and-views.js` | `WINS` (the win patterns, copied from `WIN_PATTERNS`) and `VIEWS` (the tabs, in order) |
| `saved.js` | `SAVED`: one row per thing the browser remembers (key, default, test). Never rename a key |
| `colours.js` | Letter colour for small text, `TEXT_MIN` and `deepen()` (readable theme colours); also `esc()` |
| `voices.js` | `SPOKEN` letters, `RECOMMENDED` and `HIDDEN` voices |
