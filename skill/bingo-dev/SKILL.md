---
name: bingo-dev
description: Develop, fix or review the BingoGenerator caller app and engine (bh-automates/BingoGenerator) with its tests, layout checks and hard-won rules. Use for any code change to the repo; use picture-bingo-generator instead to make a new bingo set.
---

# Developing BingoGenerator

The repo makes printable picture-bingo sets and a caller web app (one self-contained HTML page, one
screen for every device, card checking, player cards on phones). Follow the routine; most bugs here
came from skipping a step. The repo's copy of this skill (`skill/bingo-dev/SKILL.md`) wins over any
other copy, and the `references/` files named below are in the repo at `skill/bingo-dev/references/`.
`CLAUDE.md` has the owner's preferences; `docs/BRIEF.md` is the brief template.

## Checks

```
python3 tests/check.py                 # FAST: after each edit (~5 s)
python3 tests/check.py layout facts    # FAST plus these browser tests (all their sizes)
python3 tests/check.py full            # FULL: once, before saying the work is done (~1 min)
python3 tests/run_ui.py --shots <test> # screenshots of a test's end state -> tests/ui/shots/
python3 generate.py status             # on main: do the built files match the source? Writes nothing
```

Each prints one line on pass and only what failed otherwise; both rebuild the generated files first.
Every browser test also fails on a script error anywhere on the page, and the static part holds the
pages to a size limit (`PAGE_LIMIT` in `tests/check.py`) and fails when a file in `src/` is missing
from `src/order.txt` (it would drop out of the page), or when a style writes a colour outside the
colour table. A script syntax error is reported with its file and line in `src/`.
A failing check is a finding: fix the code (or a test that is genuinely wrong, saying why), never
loosen a check to make it pass.

## Map

- `AGENTS.md`: the map, with where to go for each kind of change. Start there.
- `src/`: the caller app's page, one folder per stage: `styles/` (numbered in the order they
  apply; `00-colours.css` is the colour table), `markup/`, then the script's `3-tables/`, `4-model/`, `5-parts/`, `6-pages/`, `7-shell/`.
  Each folder's README lists its files. `src/order.txt` is the one list of what is joined, in
  order: the page is those files exactly as written (`engine/source.py`). `grep -rn` the id, class
  or function across `src/`, then read that file (in `styles/` the lines are long: read around the
  hit). The script is still in the order it was written, so the list takes turns between folders.
- `engine/caller.py`: what the build fills into the page (`game_data()`, `caller_html()`, the
  icons). The app's two tables: `WIN_PATTERNS` (Python, in `caller.py`, one row per win pattern:
  tile, picture, link word, squares judged) and `SAVED` (`src/3-tables/saved.js`, one row per
  thing the browser remembers: key, default, test).
- `engine/pages.py` print layouts · `planner.py` columns and cards · `svgkit.py`, `theme.py`
  drawing (`Theme.look()` = theme colors + the building preset's `look`, set by `use_preset()` in
  `resolve()` in `build_set.py`) · `qr.js` QR codes · `pdf.py` printing.
- `generate.py`: the command line only. Each command's work is in `engine/`: `build_set.py` (make a
  set, `DEFAULTS`), `card_record.py` (`cards.json`), `library_index.py` (`index`), `app_files.py` +
  `offline_worker.js` (icons, manifest, `sw.js`), `built_files.py` (`put()`, `status`), `version.py`
  (app version), `skill_zip.py`, `export_zip.py`, `new_theme.py`.
- `library/<theme>/`: `theme.json`, `icons.py`, `scenes.py`, `generations/<set>/`. `library/featured.json`: the
  first-visit game by month.
- `tour.html` + `tour/`: the How It Works page (hand-written, linked from Game Setup, saved offline once opened).
- `fonts/` + `engine/fonts.py`: the fonts printed sheets carry inside the page, one row per face.
- `tests/`: `check.py`, `check_library.py`, `run_ui.py` + `ui/*.js`, `snapshot.py`.

## Routine

1. **Branch** from the latest main: `git fetch origin && git checkout -B <name> origin/main`
   (from an unmerged branch if the change depends on it; say so). Never commit to main.
2. **Find the recipe** below and read only the reference it names.
3. **grep before you edit**: every use of a thing across `src/` and `tests/` before renaming or
   moving it. Edit with exact, unique replacements. A new file in `src/` needs its line in
   `src/order.txt`, at the place its code belongs in the page.
4. **Change**, running FAST after each edit.
5. **Test**: add or update a test that fails without the change (`references/tests.md`).
6. **Look** (visual changes): screenshots only at the sizes and modes the change touches; read them
   and go through the Design checklist below.
7. **FULL.** Larger changes (several areas, a new pop-up, a layout change): run the bingo-reviewer
   and fix its findings.
8. **Docs** that describe what changed: README (users), `docs/WALKTHROUGH.md` (internals),
   CONTRIBUTING and the picture-bingo-generator skill (theme authors), this skill.
9. **Commit source only**, then push and give the compare link
   (`https://github.com/bh-automates/BingoGenerator/compare/main...<branch>?expand=1`):
   ```
   git add -A && git reset -q -- index.html sw.js manifest.webmanifest library/index.json \
     skill/picture-bingo-generator.zip 'library/*/generations/*/caller.html' \
     'library/*/generations/*/game.json' 'library/*/svg/*'
   ```
   A new saved set commits its `settings.json`, `cards.json` and PDFs; its `game.json` and `caller.html`
   are built files like the rest. The body lists user-visible changes and **Calls I made**.
10. **Report** in plain language: what changed for the caller and players, fixes along the way,
    Calls I made (one line each), checks run, and what only a real device can confirm (Limits).
    Screenshots of visual changes only, combined into one side-by-side image.

## Your own calls

- **Decide and note** (don't ask): spacing, sizes, token colors, copy, which free key, edge cases,
  behavior while Game Setup is open, test design, doc wording. List each under Calls I made.
- **Ask first** (all questions at once, before building): removing or renaming something the caller
  can see; layout structure (the three screen-shape layouts, tab order, top bar); anything players
  see on phones or printed cards; new dependencies; saved-data changes old data might not survive;
  raising a page size limit in `tests/check.py`.
  For a big redesign, show 2–3 options side by side on one canvas.
- **When goals conflict:** works at a real party (phone in one hand, kids, maybe offline) > readable
  across the room on a TV > nothing moves > looks premium and consistent > fewer taps. Still tied:
  the option closest to what exists.
- **Briefs and batches** (`docs/BRIEF.md`): fill blanks from this skill; no Checkpoint means build
  unless Ask-first applies; a batch is one branch with one test-and-screenshot pass.

## Checklist

**Design** (`references/design.md`)
- Nothing moves: long text shrinks to one line, empty slots keep their space, fixed boxes never grow.
- An on/off setting gets a switch row, a key in the ? list, an on-screen note, a row in `SAVED`
  (read and written through `store`), and a decided behavior behind Game Setup.
- Menus behave alike: key and Esc close them, focus returns to Controls, Space still calls; calling
  keys wait while a menu is open.
- Hidden means collapsed (space given back) unless asked; ask if collapsing would jump during play.
- The top bar stays ⌨, Controls, Full Screen; new things go inside Controls.
- Dark Mode on every new surface, using the stage tokens (`--sface`, `--sink` …), never hard-coded colors.
  The `readable` test measures contrast in light and Dark: add a new surface's state to it.
- A style file never writes a colour: a rule uses a name from the colour table
  (`src/styles/00-colours.css`, one row per colour) or a job name that points at one. To recolour one
  thing, point its rule at another row or add a row; edit a row's value only to change that colour
  everywhere it is used. The check fails a colour written in any other style file.
- Theme colors can be pale: white text goes on `--inner-deep` / `--outer-deep`, theme-colored text
  uses those or `--outer-ink` / `--subtitle-ink`, never `--inner` / `--outer` themselves.
- Destructive actions take two taps; never take over (no automatic full screen, pop-ups off by
  default, only the call is spoken).
- Phones first: nothing needs hover or a keyboard; icons without labels at ≤1100 px wide.
- Called items use their letter's tint and the faint check; one primary button per screen; Game
  Setup uses its one type scale.
- Master board: called squares are ringed in their letter's colour, uncalled pictures are at 50%
  with colour kept, the same on phone and laptop, light and Dark (`board_look`). Don't give one
  screen or mode its own rule.
- Phone tap sizes: 44px upright; on its side the tabs row stops at 36px, because 38 flips the
  75-ball board's layout (`board_fit`, `phone_touch`).
- The bingo banner on phones lives in the top bar, never over the picture or Controls.
- Line up with existing edges and centre lines, measured in a test.

**Caller screen** (`references/caller-screen.md`)
- A new pop-up sits inside `#stage`, joins the three open-pop-up lists, and has a dark look.
- Esc closes one layer per press and never the caller screen.
- Everything fits at every shape, down to 568 px wide and ~300 px tall sideways phones; the tabs
  panel never scrolls.

**Input and sound** (`references/input-and-sound.md`)
- Keys ignore fields, modifiers and key repeat, and do nothing in player mode or behind a confirm.
- Long-press takes the touch (`touchstart` + `preventDefault`); CSS alone fails on phones.
- Voices: Device Default first and default; keep re-reading `getVoices()`; streamed voices last.

**Data and print** (`references/data-and-print.md`)
- Printed cards never change: each set's `cards.json` is the record, never edited and never changed by a rebuild;
  player cards match them square for square.
- Fonts come from `fonts/` (a row in `engine/fonts.py`), never from whatever a computer has installed.
  The browser tests (`run_ui.py`) ask no outside service for anything; `snapshot.py` still opens the
  real pages, Google Fonts link and all.
- `art_key()` and `artKey()` match; old saved data still loads; `SAVED` keys are never renamed, and
  a saved value of the wrong kind reads as its default (`saved_damaged`).
- A win pattern is one row of `WIN_PATTERNS`; never write its squares or names anywhere else
  (only Line's any-line rule and "2 lines" wording live in the page).
- Python 3.9; offline single file; `sw.js` fetches pages `no-cache`; QR codes decode.
- Generated files are never hand-edited and stay out of branch commits.
- The page is `src/order.txt`'s files joined as written: a file that isn't listed isn't in the page,
  and the order is the order styles apply and the script runs.
- Kid-facing facts are true, hedged where needed, under ~90 characters.

## Recipes

| Change | Where | Read | Check |
| --- | --- | --- | --- |
| Style or spacing on the caller screen | `src/styles/`: grep the selector, edit the rule that wins | design | FAST + the area's test (`layout`, `header`, `one_screen`); shots |
| New on/off setting | row in `#callBody`/`#gameBody` (`src/markup/`), row in `SAVED` + `store` load/save, key + ? list, `flash()` note | design, input-and-sound | FAST + `shortcuts controls saved_damaged` |
| New win pattern (Ask first) | a row in `WIN_PATTERNS` | data-and-print | FAST (runs `patterns`) + `player` |
| New pop-up or menu | markup in `#stage` (`src/markup/`), open/close function, the three lists (`src/6-pages/caller-screen.js`), dark CSS | caller-screen | FAST + `presenter_popups fullscreen_esc` |
| New keyboard shortcut | key handler (`src/7-shell/keyboard.js`), ? list, README keys | input-and-sound | FAST (runs `shortcuts`) |
| Fit or layout on phones | fit functions (`fitHalo`, `fitCells` …, in `src/5-parts/`) + media CSS | caller-screen | FAST + `landscape_fit phone_side_fit board_fit header_countdown`; shots |
| Calls, hand marks, wins | `next`, `toggleCall`, `evalCard`, `updateWinners` (`src/4-model/`) | data-and-print | FAST + `patterns card_check presenter_look` |
| Player card | `startPlayer` (`src/6-pages/player-screen.js`), `src/5-parts/player-card.js` | data-and-print | FAST (runs `player`) |
| Read-aloud or Voice list | `say`, `fillVoices`, `deviceVoice` (`src/7-shell/read-aloud.js`), lists in `src/3-tables/voices.js` | input-and-sound | FAST + `voices` |
| Printed sheets (Ask first) | `pages.py` | data-and-print | FULL + `generate.py build --theme christmas --sample`; snapshot shows which pages changed |
| New theme, pictures or facts | `library/<theme>/` (picture-bingo-generator skill, CONTRIBUTING) | data-and-print (Content) | FAST |
| Offline worker | `engine/offline_worker.js` | data-and-print | FULL (runs `sw`) |
| Refactor or cleanup, output unchanged | anywhere | tests (snapshot) | FULL + snapshot compare; a move with no rewrite also compares the built `index.html` and every `caller.html` with main's, byte for byte apart from the app version |

## Limits: say these, don't hide them

Headless Chrome can't enter real full screen, keep a screen awake, play speech, show hover on
touch, or scan a QR code with a camera. After changes in those areas, list exactly what to try on a
real phone, laptop and TV.
