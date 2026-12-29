# BingoGenerator: the map

Printable picture-bingo sets and a caller web app (one self-contained page). This file only says
where things are. Rules and routine: `skill/bingo-dev/SKILL.md`. Owner's preferences: `CLAUDE.md`.

## Folders

| Where | Its one job |
| --- | --- |
| `src/order.txt` | The caller page's files, in the order the build joins them |
| `src/styles/` | Styles, numbered in the order they apply (a later file wins) |
| `src/markup/` | The page's HTML: head, player card, caller screen, pop-ups, Game Setup |
| `src/3-tables/` | Built-in data, `SAVED`, colour rules, voice lists |
| `src/4-model/` | The game: state and saved game, calls, wins, the player's marks |
| `src/5-parts/` | One file per thing drawn on screen |
| `src/6-pages/` | The caller screen, Controls, Game Setup, the player's screen |
| `src/7-shell/` | Saved-settings store, timers, taps and keys, read-aloud, start-up |
| `engine/caller.py`, `source.py` | What the build fills into the page (game data, `WIN_PATTERNS`, icons); joins `src/` exactly as written |
| `engine/build_set.py`, `library_index.py` | Makes a set (settings, plan, cards, sheets, `game.json`, `caller.html`); `index` (every set's built files, `index.html`) |
| `engine/` (the rest) | Print layouts (`pages.py`), cards (`planner.py`), the printed-cards record, built-file writer, version id, app files, skill zip, `export`, `new-theme`, drawing, PDF, fonts, `qr.js` |
| `generate.py` | The command line only: the options, and what each command calls |
| `library/<theme>/` | A theme's pictures, scenes and saved sets |
| `tests/` | `check.py`, the browser tests in `ui/`, `snapshot.py` |
| `fonts/`, `tour.html`, `tour/`, `app/`, `docs/`, `skill/` | Print fonts, the How It Works page, app icons, docs, the two skills |

Each `src/` folder's README lists its files. The script is still in the order it was written, so `src/order.txt` takes turns between stage folders.

## Where to go

| To change | Go to |
| --- | --- |
| A colour, size or spacing | `src/styles/`: grep the selector, edit the rule that wins. Colours are names from the colour table, `00-colours.css` (its README says how) |
| Words, buttons or a pop-up's layout | `src/markup/` |
| A win pattern | `WIN_PATTERNS` in `engine/caller.py` |
| Something the browser remembers | `src/3-tables/saved.js` (read and written through `src/7-shell/store.js`) |
| Voices and read-aloud | `src/3-tables/voices.js`, `src/7-shell/read-aloud.js` |
| Calling, undo, New Game | `src/4-model/calls.js`, `new-game.js`, `src/7-shell/undo-and-holds.js`, `auto-call.js` |
| Who has bingo | `src/4-model/wins.js` |
| The call, the tabs panel, how they fit | `src/5-parts/now-calling.js`, `now-calling-fit.js`, `tabs-panel.js` |
| Controls and Game Setup | `src/6-pages/controls*.js`, `game-setup*.js` |
| The player's card | `src/4-model/player-*.js`, `src/5-parts/player-card.js`, `src/6-pages/player-screen.js` |
| Keyboard shortcuts | `src/7-shell/keyboard.js` (and the list in `src/markup/pop-ups.html`) |
| Printed sheets | `engine/pages.py` |
| A theme, pictures or facts | `library/<theme>/` |
| The offline worker | `engine/offline_worker.js` (written as `sw.js` by `engine/app_files.py`) |
| A build option or its default | `DEFAULTS` in `engine/build_set.py`, the flag in `generate.py` |
| Add a file to the page | Put it in its stage folder and add its line to `src/order.txt` |
| Anything else | `grep -rn '<id, class or function>' src/` |

## Commands

```
python3 tests/check.py                 # fast check, after each edit
python3 tests/check.py full            # every check, before pushing
python3 generate.py index              # build index.html and every caller.html
python3 generate.py status             # on main: do the built files match the source?
```

Built files (`index.html`, `caller.html`, `game.json`, `sw.js`, `library/index.json`) are never hand-edited or committed from a branch.
