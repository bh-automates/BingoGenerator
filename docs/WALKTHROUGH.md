# How the code works

A step-by-step walkthrough of BingoGenerator. For usage, see the main README.

## 1. The big idea

Nothing is drawn in a design program. Everything is **text that describes
pictures**, which is why it can be parameterized:

1. **Icons are SVG code.** Each picture is a few dozen lines of shapes
   (`<circle>`, `<path>`, `<rect>`) on a 100×100 grid. SVG scales to any size
   without blurring, so the same icon works in a 0.6" bingo square and a 1.2"
   calling card.
2. **Pages are HTML + CSS.** Cards are laid out like a web page, but measured in
   inches (`width:5.5in`), so the browser places everything exactly on paper.
3. **A headless browser prints the HTML to PDF.** Chrome does this from the
   command line, with no window: `chrome --headless --print-to-pdf=out.pdf page.html`.
4. **Python glues it together.** It decides which pictures go on which card,
   fills the HTML templates, and calls Chrome.

```
settings ─► generate.py (the command line) ─► engine/build_set.py
                      ├─► engine/theme.py (loads library/<theme>/: icons, scenes, look)
                      ├─► engine/planner.py (columns + cards)
                      ├─► engine/pages.py (HTML) ─► engine/svgkit.py (outline + finish)
                      └─► engine/pdf.py (Chrome) ─► PDFs (+ settings.json)
```

## 2. Engine vs. library

The **engine** (`engine/`) is generic and never mentions Christmas. A
**theme pack** (`library/<slug>/`) supplies everything theme-specific:

- `theme.json` — the name, card text (title, FREE square), the **look**
  (frame, title and letter colors, fonts), the **drawing** notes (style
  description, palette, outline color and width, so new icons match), the
  scenes to rotate, and **presets**: named picture lists in priority order.
  Optional per preset: **`categories`** per column
  (`{"B": {"name": "Treats", "pictures": [...]}, ...}`, the name optional) puts each
  column's own pictures under it, like 75-ball bingo's B 1–15 (Standard Bingo) or
  themed columns; **`style`** picks one of the theme's drawing styles; **`text`** and
  **`scenes`** replace the theme's; **`look`** recolors the frame, title and letters (only the keys
  it sets; `letter_colors` may list just some letters). `resolve()` hands the preset to
  `Theme.use_preset()`, so `Theme.look()` returns the preset's colors for that build (Baby Shower
  draws its pictures once and colors its boy, girl and surprise presets differently).
- `icons.py` — `ICONS = {"Name": "<svg markup>"}`, and optionally
  `STYLES = {"style": {same names: markup}}` when one theme is drawn several ways
  (Standard Bingo draws "1"…"75" as plain numerals, balls, fireworks and seasons).
- `scenes.py` — `SCENES = {"name": function}` (optional).
- `generations/<name>/` — a saved run: `settings.json` holds every option,
  the exact picture list and column plan, plus the PDFs. Rebuild it with
  `build --config .../settings.json`.

`engine/theme.py` loads a pack with `importlib` (so pack folders don't need to
be Python packages), merges the theme's look over neutral defaults, and gives
the layouts two functions: `icon_svg(name, finish)` and `scene_svg(...)`.

## 3. How an icon is built (`library/<theme>/icons.py`)

```python
I["Candle"] = f'''
<ellipse cx="50" cy="88" rx="34" ry="8" fill="{GOLD}"/>          # gold dish
<rect x="37" y="40" width="26" height="46" fill="{R}"/>          # red candle
<path d="M50 8 Q62 22 58 30 Q54 37 50 37 Q42 36 42 29 Q42 20 50 8 Z" fill="{ORANGE}"/>  # flame
{holly_leaf(36,84,190,0.55)}{holly_leaf(64,84,-10,0.55)}{berries(50,86,3.5)}
'''
```

- **Coordinates:** (0,0) is the top-left, (100,100) the bottom-right. Later
  shapes paint over earlier ones, so draw back to front.
- **Path commands:** `M` = move to, `L` = line to, `Q` = curve (one control
  point), `C` = curve (two), `A` = arc, `Z` = close the shape.
- **One palette** (`R`, `G`, `GOLD`, `SKIN`, `INK`…) at the top of the file
  keeps every icon in the same colors.
- **The shared look comes from `engine/svgkit.wrap_icon()`:** it wraps each icon in
  `<g stroke="<outline color>" stroke-width="<outline width>" stroke-linejoin="round">`
  (both set in theme.json), so every shape gets the same rounded outline. Shapes that shouldn't be outlined
  (eye dots, highlights) say `stroke="none"`.
- **Reusable helpers:** `holly_leaf()`, `berries()` and `star_pts()` (computes
  the corners of any star) are used across many icons.
- **Outline trick for thick lines** (candy cane, rocking horse legs): draw the
  same path twice, wide and dark first, then narrower and colored on top. A
  third pass with `stroke-dasharray="8 8"` makes the candy-cane stripes.

**Drawing style vs. finish.** These are two different things:

- The **drawing style** (cartoon, flat, realistic-ish, line art…) is decided
  when a theme's icons are drawn. Changing it means redrawing, so it lives in
  `theme.json` → `drawing.style` as instructions for whoever draws more icons.
- A **finish** is applied at print time to any theme (`engine/svgkit.py`):
  - `color` — as drawn.
  - `pastel` — a regular expression finds every `#RRGGBB` color and blends
    it 45% toward white.
  - `grayscale` — keeps only the brightness (`0.299·R + 0.587·G + 0.114·B`).
  - `coloring` — keeps the dark ink lines and fades fills to near-white.
  - `sketch` — adds an SVG `feTurbulence` + `feDisplacementMap` filter that
    gently wobbles every line, for a hand-drawn look.

## 4. The game logic (`engine/planner.py`)

**Column plan**, `plan_columns(pool, per_letter, fix_letters, alpha)`:

1. Take the first `5 × per_letter` icons from the theme (themes list icons in
   priority order, so difficulty 7 uses the top 35 and difficulty 12 the top 60).
2. If `fix_letters`, a picture whose name starts with B, I, N, G or O goes
   under that letter. If a letter has more matches than slots, random ones stay
   and the rest go back into the pool.
3. The remaining pictures are sorted A–Z (`alpha`) or shuffled. They fill the
   empty slots left to right, B first and O last, so B gets the earliest names.
4. If `alpha`, each column is then sorted A–Z. That's why "Bells" sits between
   "Angel" and "Candle".

**Categories per column**, `category_columns(categories, per_letter)`: when the
preset has `categories` (`Theme.categories()` reads them), the plan is simply the
first `per_letter` of each category in listed order (B 1–8, I 16–23 … for 8 per
letter), and `fix_letters` / `alpha` don't apply. `plan()` in `engine/build_set.py` picks between
the two. Category names print under each letter on the caller's sheets and travel
in `game.json` → `categories`. They're part of the preset, not a saved setting, so
a saved set rebuilds from its preset like its picture list does.

**Cards**, `make_cards(groups, count, free_space, seed)`: for each card, pick
5 random pictures from each column (4 from N when there's a FREE space). A card
is reduced to a "fingerprint" (the sorted pictures in each column) and stored
in a `set`. If a new card's fingerprint is already in the set, it's thrown
away, which guarantees every card is different.

**Seeds:** `random.Random(1225)` makes the "random" choices repeatable. The
same seed always produces the same cards, which is how the default config
recreates the printed set. Change `card_seed` to get a fresh set.

## 5. The layouts (`engine/pages.py`)

- **Two cards per sheet:** each `.page` is the paper size
  (`@page{size:11in 8.5in}` for landscape). It holds two `.card` halves and a
  dashed `.cut` line positioned exactly at the middle.
- **Square cells (landscape):** a 5.5"-wide card leaves room for 5 columns of
  0.93", and CSS grid makes the rows the same height:
  `grid-template-columns:repeat(5,0.93in); grid-template-rows:repeat(5,0.93in)`.
- **Portrait:** each card is 8.5"×5.5", so cells are wide and the name sits
  beside the picture.
- **The serif "I":** B‑I‑N‑G‑O letters use Bitter Black, a slab serif, so the
  I has top and bottom bars.
- **Text that always fits:** a small script (`FIT_JS`) runs before printing.
  For each name it checks whether the text overflows its box and lowers the
  font size in ¼-pt steps until it fits. Long words like "Gingerbread" shrink
  slightly; short ones stay big.
- **Header scene:** an SVG absolutely positioned behind the title.
  `preserveAspectRatio="xMidYMax slice"` keeps the ground anchored to the
  bottom, and the script sizes it to end right at the letters. Colors and fonts
  come from the theme's `look` (the CSS has `__TOKENS__` that `_skin()` fills in). A white
  `text-shadow` glow keeps the title readable. Scenes rotate by card number
  (`scenes[(num-1) % len(scenes)]`).
- **Legend:** both pages use the same grid, so the calling cards line up over
  the master sheet. Row height is `min(0.98in, 8.55in / per_letter)`, so 6–15
  rows always fit on one page. From 13 per letter up, the pictures take a
  larger share of each short row and the letters get a little smaller. Calling cards get a light tint with
  `color-mix(in srgb, <letter color> 11%, white)` and a pre-drawn checkmark.
- **Printer-friendly:** everything sits on white. Letter tiles are outlines,
  not solid fills, and the only solid color areas are on the master sheet's
  column headers.

## 6. The caller app and database (`src/`, `engine/caller.py`, `generate.py index`)

- **Where the page's code is:** the caller page's styles, markup and script are the files in
  `src/`, in stage folders named the way the work flows: `styles/`, `markup/`, then the script's
  `3-tables/` (the values it runs on), `4-model/` (the game: calls, wins, what is saved),
  `5-parts/` (one file per thing drawn), `6-pages/` (the screens) and `7-shell/` (saved settings,
  timers, taps, start-up). `src/order.txt` is the one list of those files, in the order they are
  joined, and `engine/source.py` joins them exactly as written into the template
  `engine/caller.py` fills in. The order is the page's order: a later style wins, and the script
  runs from the top. The script's files are still in the order the code was written, so the list
  takes turns between stage folders. Each folder's README lists its files, and `AGENTS.md` says
  where to go for each kind of change. `tests/check.py` fails if a file in `src/` is missing from
  the list, or the list names a file that isn't there.
- **`game_data()`** turns a saved set into plain data: the column plan, the
  theme's colors, the scene names, and every card as a list of 25 squares
  (`null` = FREE). It also includes `assets` (the set's pictures and scenes
  as SVG). It's saved as `game.json`, so the file is a complete game on its
  own. The library page leaves `assets` out of its built-in copy, because it
  already stores pictures once per theme.
- **`caller_html(games_by_theme, library)`** builds one HTML file with the
  data embedded as JSON. Pictures and scenes are stored once per theme
  (`themes[slug].icons / .scenes`), and the games just list picture names, so
  a library of many sets stays small. With `library=True` the page shows a
  Theme → Saved set picker.
- **Random calls** use `crypto.getRandomValues` to pick from the pictures not
  yet called, so nothing repeats.
- **The board and the history** are drawn from the `called` list. Clicking a
  tile adds it to or removes it from that list, so hand-marking and random
  calling share one record.
- **Read-aloud** speaks the letter as one utterance, spelled the way it
  sounds (`{B:'bee', I:'eye', N:'en', G:'gee', O:'oh'}`) so voices don't say
  "capital B". When it ends, it waits 500 ms, then speaks the picture name in
  lowercase, so it's read as ordinary words. A 1.5 s fallback covers browsers
  that never report "ended".
- **Auto-call** runs only while "Auto-call" is ticked *and* Pause is off.
  `runTimer()` checks both every time either one changes.
- **Print this set:** each game records its PDFs' repo paths (`files`). The page
  works out the link from where it's opened. Inside the repo (`file:`, `*.github.io`,
  localhost) it uses a path relative to the page. Anywhere else it uses
  `<repo>/raw/main/<path>`. The folder link is `<repo>/tree/main/<folder>`.
- **Source line:** the build reads `bingo.json` (or else the git remote; see `repo_source()` in `engine/version.py`) and
  stores the repo link and the day the page last changed in the page, so anyone holding a
  copy can tell where it came from.
- **Header scenes** go inside a centered banner. **New game** advances
  `sceneIx`, which is saved along with the calls.
- **Card checking** (the card pop-up from Cards and Winners, and the bingo
  detection after each call: `evalCard()`) marks each square that's been called (or is FREE),
  then tests the win conditions that are ticked:
  - **Line:** any of the 12 lines (5 rows, 5 columns, 2 diagonals).
  - **Four Corners:** squares 0, 4, 20 and 24.
  - **X:** both diagonals (9 squares).
  - **Plus:** the middle row and middle column (9 squares).
  - **Picture Frame:** the outside edge (16 squares).
  - **Cover All:** all 25 squares.

  Every pattern is one row of the `WIN_PATTERNS` table in `engine/caller.py`
  (tile id, link word, names, hover text, squares). The Win With tiles and
  their little pictures (`win_tiles()`, `pattern_glyph()`) are drawn from it
  at build time, and the page gets the same rows as `WINS`: `SHAPES` (every
  pattern but Line), `WIN_IDS` and `WIN_KEYS` are made from them and shared
  by the caller's `evalCard()` and the player card's `playerEval()`; the
  player link carries them as `win=line,corners,x,plus,frame,cover`. A new
  pattern is a new row: its tile, picture, link word and messages follow.
  Only Line's any-row-column-or-diagonal rule (`LINES`) and its "2 lines"
  wording sit outside the table. The `patterns` test checks that each tile's
  picture lights exactly the squares the app judges.

  Every square in a winning pattern is highlighted, and the ticked conditions
  are saved in `localStorage`. `evalCard()` holds this logic and is shared by
  the card pop-up and `updateWinners()`, which re-runs it for every card after
  each call (cheap: 30 cards × 12 lines) and gives new winners the chime and
  the bingo moment. The Cards tab marks winners; tapping a number (there or on
  Winners) opens that card's map. `winLog()` works out, per card, the call on
  which it first won, for the Winners tab.
- **Everything the browser remembers** is one row of the `SAVED` table in
  the page (`src/3-tables/saved.js`): a short name, the storage key (the old
  `bingo-caller:` / `bingo-player:` keys, unchanged), the value used when
  nothing is saved, and for some rows a test. `store.get(name, tail)`,
  `store.set(name, value, tail)` and `store.del(name, tail)` are the only
  way in or out (`tail` is the set or theme id for keys that end in one).
  `store.get()` checks what it reads: a value of the wrong kind (damaged,
  or left by something else) reads as the row's default, so bad saved data
  can never stop the page. A new setting is a new row. `saved_damaged`
  starts the caller with every one of its rows damaged; `player` does the
  same for the player card's rows.
- **State** is saved per game in `localStorage` (in `try/catch`, since some
  viewers block it). That includes which set was open last.
- **Old games start fresh:** `save()` stores the time (`at`) with the calls.
  `load()` runs `freshIfOld()`: a game with calls whose `at` is more than
  `STALE_MS` (6 hours) ago, or missing (saved before games carried a time),
  is copied to `KEY():prev` and the page opens on a new game (next scene and
  fact round, like New Game). While `restoreGame` is set and nothing is called,
  the start screen (`.s-start.has-restore`) shows "Started fresh · last game
  <day>, N called" with **Restore** (`#sRestore`, a click on `#sNow`), which
  survives reloads; on phones (upright, or sideways and short) only a
  **Restore Last Game** button shows, in place of the Cards line, so the board
  keeps its room. `restoreLast()` puts the calls, scene and round back. The
  old game stays in `:prev` until the new one reaches `KEEP_PREV` (3) calls, so
  a stray call plus Undo brings the offer back. `visibilitychange` runs
  `recheckSaved()`: if storage holds a newer save of this game (another tab or
  window played since), the tab reloads that game with `load(G)` instead of
  setting anything aside from its own stale copy; otherwise it runs
  `freshIfOld()`. Player mode skips it. `old_game` checks it (including two
  tabs and short phones).
- **Pop-up dialogs** (`confirm`) are blocked in some viewers, so New game uses
  a two-tap confirm instead. The page also forces a light color scheme and
  sets button text colors explicitly; buttons don't inherit text color, so in
  dark mode they could otherwise turn white on white.
- **Open game file…** reads the file, then `openGameText()` adds its `assets` pictures
  (creating the theme if the page didn't have it), then puts it in the
  hidden Theme/Version pickers (and so the gallery). It works on both the library and single-set pages.
- **`generate.py index`** walks every theme pack. It:
  - writes each picture to `library/<theme>/svg/<word>.svg`;
  - rebuilds every saved set's `game.json` and `caller.html` from its
    `settings.json` (the same seeds give the same cards), refusing to write
    anything for a set whose rebuilt cards differ from its `cards.json`.
    That file is the record of the printed cards: `build --save-as` writes it
    with the PDFs (one row per card, 25 squares, `null` = FREE), and no
    rebuild changes or invents one (only `--save-as NAME --force` replaces a
    set on purpose; a set with no record, or one with no card list, stops the
    build). `check_library` also fails a pull request whose `cards.json`
    differs from main's. `game.json` and `caller.html` are built files;
  - writes `library/index.json`;
  - writes the library caller to `index.html`;
  - zips `skill/picture-bingo-generator/` into `skill/picture-bingo-generator.zip`,
    ready to upload to Claude.

  Every one of those files goes through `put()` in `engine/built_files.py`, which writes
  a file only when its content changed. A caller page carries the day it was
  built ("library updated ..." in Game Setup); when a rebuilt page differs
  from the saved one only in that date, `put()` keeps the saved page, so the
  date means "last changed" and the same source builds the same files on any
  day. The skill zip is stored uncompressed with a fixed date for the same
  reason. (The app's PNG icons are the exception: they are redrawn only where
  `rsvg-convert` is installed, and `status` does not look at them.) The
  offline cache name in `sw.js` is made from the page, the tour and every
  other file the worker keeps (each set's PDFs and `game.json`, the icons),
  so it changes exactly when one of them does. `python3 generate.py status` runs the same build without writing
  and lists any built file that no longer matches the source: on `main` it
  should say ok (the workflow runs it after each rebuild); on a branch the
  built files are expected to lag.

### The caller screen, countdown, winners log

- **One screen:** the caller is the `#stage` element, opened once at start-up
  (`openStage()`, the last line of the script; player mode never opens it).
  There is no separate normal view, presenter mode or hidden old page. The
  game state is `called` (the call order): a call goes through `next()`, a
  hand mark on the Master tab through `toggleCall(name)`, and both end in
  `render()`, which runs `updateWinners()` (bingo detection, chime, bingo
  moment) and redraws the screen.
- **Full Screen** (`#sFull`, **F**): `toggleFull()` asks for real full screen on
  `#stage` (`requestFullscreen`) or leaves it; `showFullBtn()` swaps the icon and
  label on `fullscreenchange`, and hides the button where pages can't go full
  screen (iPhone Safari). Everything that must show in full screen lives
  inside `#stage` in the markup: the settings bodies in the Controls drawer,
  and the pop-ups (BINGO banner, keyboard help, Clear the Boards?, big QR
  code) and Game Setup (`#info`). On entering
  full screen, `navigator.keyboard.lock(['Escape'])` (Chrome, Edge) hands Esc
  to the page: the pop-up handlers close the top layer, and the F-key handler
  leaves full screen only when no pop-up is open (holding Esc still leaves at
  once). Browsers without Keyboard Lock take Esc themselves, so leaving full
  screen always runs `closePresenterPopups()`. Esc never closes the caller screen; Game Setup's
  Esc only acts when it's the top layer. The shortcut handler ignores keys
  another handler already used (`defaultPrevented`) and every calling key
  while Game Setup is open. New Game never asks for full screen.
- **Controls drawer** (`#sDrawer`, **W**): drops down over the content (absolute, under
  the top bar, so it never steals height from the panel). Its two headings are
  `.tog[data-sec]` buttons, so Call Settings and Game Settings fold up like any
  collapsible section (state in `bingo-caller:collapsed`). Its last child,
  `.dsetup`, holds the Game Setup button (`#sSetup`); it's `position:sticky;
  bottom:0`, so it stays in sight when Controls scrolls on a phone (the drawer
  has no bottom padding; the strip carries it). Opening Game Setup closes
  Controls and vice versa; New Game closes it.
- **Game Setup** (`#sSetup` in Controls, **E**, `setInfo()`): `#info` sits
  absolutely over the screen below the top bar and scrolls on its own. Closing
  it puts focus on the Controls button.
- **Layouts:** pure CSS media queries:
  - `(orientation:portrait)` stacks the call over the tabs panel, with the call
    buttons pinned along the bottom;
  - `(orientation:landscape)` turns `.s-main` into `display:contents` so the
    panel (`--sidew`, about 42vw) spans the full height on the right and the
    call buttons (`.s-bar`) sit under the picture on the left;
  - `(orientation:landscape) and (max-height:520px)` tightens everything for
    a phone on its side (panel half the width);
  - at 1100 px and narrower, or on short screens, the top bar buttons are
    icons only; below 600 px wide or 520 px tall the scene is hidden.

  The browser re-applies them on rotation, and the panel re-fits through its
  `ResizeObserver`; `renderStage()` runs again after fonts load and on
  `load`, so a remembered tab is sized right after a reload.
- **Tabs panel:** `renderStageStatus()` draws one of four tabs (`sView`, saved
  as `bingo-caller:stageView`):
  - **Master** (`board`): when a column is at least 88 px wide and a tile at
    least 58 px tall, a `.s-mb.named` grid of pictures with names (click or
    Enter marks by hand). Otherwise a pictures-only mini board: it works out
    the tile size for three layouts (letters across, letters down the side, or
    two half-boards side by side) and uses whichever gives the biggest tiles;
    in landscape, tiles under 34 px add `.wide-board` (panel 48vw). A tap
    shows `#sTip` with the letter, name and a **Mark / Unmark** button.
  - **Called** (`called`): every call, newest first, with its call number.
  - **Cards** (`cards`): a count line, then every card's status
    (`evalCard`), sized by `fitCells()` (every column count is tried and the
    biggest squares that fit win; tiny screens stop at a readable size and
    scroll).
  - **Winners** (`wins`): the winners log (`winLog`).

  It reruns after every call, whenever the win conditions change, and whenever
  the panel changes size. The eye hides the panel completely: with `.status-on`
  off, `.s-side` becomes an absolutely placed eye button (top-right, under the
  top bar), the landscape grid drops to one column so the call centres, and
  `placeRecent()` puts the recent-calls column just right of the picture. On
  upright phones the picture grows (`min(46vh,80vw)`) and the recent calls
  become a row in a second grid row under the fact. `refitCall()` re-runs the
  fitting whenever the panel is shown or hidden.
- **Countdown:** auto-call schedules one call at a time with `setTimeout` and
  records when the next is due (`nextAt`). `drawCountdown()` animates the bar
  with `requestAnimationFrame` until then. On a phone on its side
  (`SHORT_LAND`, the `max-height:520px` landscape query) it writes the short
  words ("Next in 6s", "Paused"); the CSS there stacks the words under the bar,
  lets the countdown shrink to a minimum (84 px, 60 px at 700 px wide or less)
  instead of overflowing into the panel, and hides the key hints in the bar.
  At 700 px wide or less the bar's buttons tighten; at 600 px or less
  (`TINY_LAND`) Call Next's text is 15px and the words are just the seconds
  ("6s", only while the panel shows), so the smallest phones (568 px) still fit.
- **Top bar, phone on its side:** `fitTop()` sets `--toolsw` (on `#stage`) to the buttons'
  width (the title row and the phone bingo banner stop just before them) and, when the title, subtitle
  and pills still don't reach no further than 8 px before the buttons, shrinks
  the title and subtitle together (down to 14 px). It measures with the widest
  pills the game can show ("40 / 40 called" and a bingo pill for every card),
  put in for the measurement and taken out again, so the title never changes
  size as the game goes on. Title,
  subtitle and pills are centred on the buttons' line (`align-items:center`,
  not baseline), and `text-box:trim-both cap alphabetic` trims each text box to
  cap height and baseline, so they centre by their letters whatever the font's
  line metrics (browsers without `text-box` keep the line-box centring).
- **Top bar, laptops and TVs:** the height is a minimum
  (`clamp(72px,12vh,130px)`) with 10 px padding, not a fixed height, so a short
  laptop screen grows it just enough to keep the pills clear of the red line.
  The title and subtitle keep their sizes (`2.6vw` up to 44 px, `1.75vw` up to
  30 px) but are also capped by the screen's height (`5.2vh`, `3.5vh`), so a
  short laptop screen doesn't need the extra height in the first place.
- **Tabs on short landscape screens** (640 px tall or less) size to their names
  with less padding, so "Winners" isn't clipped.
- **Winners log (`winLog()`):** for each card, it notes the call number on
  which each square was called. Each pattern finishes on the latest call
  among its squares, and the card's first win is the earliest of those across
  the ticked patterns. It needs no saved history, so Undo and changing the win
  conditions keep it correct. Same call number = tie.
- **Chime:** two short sine notes made with the Web Audio API, so there's no
  sound file to load. It plays with the banner only when a call creates a new
  winner.
- **Top bar and start screen:** `showScene()` puts the theme scene at the left
  of the top bar (`.sl`; its SVG ids get a `-p` suffix so they don't clash with
  the hidden old top bar's copy), under a white wash so the title reads.
  `renderStageStatus()` writes the called / bingos pills into `#sCountTop`.
  With no calls, `renderStage()` draws the start screen (redrawn when Win With
  changes, and after `newGame()`): `.s-setup` (the theme's `themeThumb()`
  picture and name, then the set line "Girl · 40 pictures · 30 cards", the
  set's name only when its theme has more than one; `#sStartSetup` reads
  "Change" on the library page and "Game Setup" on a set's own page, and opens
  Game Setup), then `.s-how` "How are you
  playing?" over `.s-ways`: the phones card (`#sQrBig`, the player QR
  `QR.svg(playerLink())`, opens `showQrBig(true)`) and the paper card (the
  set's `files.cards` / `files.legend` through `fileHref()`, as in
  `showPrint()`). A set without a player link drops the phones card; an opened
  game.json drops the paper card too (its PDF paths are relative to wherever it
  came from), along with the heading; with neither card it says "Get ready…".
  Then the ticked patterns and Restore; `#sNextL` reads "Call First Picture".
  Sideways phones (max-height 520px) hide the heading, the big printer and the
  notes so the QR stays at least 90px; at 340px tall and under the Win With
  line goes too (80px QR), and with Restore showing the QR shrinks to 22vh to
  make room (test `start_setup`, with and without Restore).
- **Get Latest Version / Reset This Device** (Game Setup → About): first
  `online()` fetches the page with `cache: 'no-store'` (6 s cap; skipped for a
  page opened from disk). Offline it only flashes a note and keeps the offline
  copy, since dropping it would leave nothing to open. Then `clearOffline()`
  unregisters the service worker and deletes its caches (giving up after 2 s),
  and `reloadFresh()` reloads with `?fresh=<time>` so the browser's own cache is
  skipped; the page strips `fresh` from the address on load. Reset (two taps,
  `#wipeBtn.armed`, red like New Game, for 3 s) also removes every
  `bingo-caller:` / `bingo-player:` key. The reload goes through `goTo`, which
  the test copy swaps out.
- **The call's letters:** `.s-call` is `overflow:hidden` (a long name never spills), so its box must hold every
  letter. A fixed 1.05em line box was shorter than most fonts' letters (a Mac's system font reaches far below
  Inter), so it uses `line-height:normal` (the font's own height, covering g, j, p, q, y) plus `padding: .11em 0
  .06em` for accented capitals and ink past the font's box. Test `name_room` measures each name's ink from the
  real baseline in four fonts (Inter, DejaVu Sans, Fira Sans, FreeSans) at 8 sizes, and checks the box ends above
  the fun fact.
- **The call:** `fitName()` shrinks a long picture name until `.s-call` no longer
  overflows (the name's span never shrinks, so the overflow is measurable);
  the fun fact is a fixed box `2.6 × --ffs` tall whenever facts are on (even
  for a picture with no fact), and `fitFact()` shrinks its text until it fits
  two lines (a one-line fact is centered). Both rerun on resize.
- **Recent calls:** `#sRecent` always holds 4 slots (`.s-pv`, letter-tinted
  with the letter in a corner; `.s-pv.empty` dashed), hidden on the start
  screen. In portrait it shares the picture's grid cell (`justify-self:end`)
  with a fixed height equal to the picture's circle, so it never changes the
  row's height. In landscape it sits at the right end of the picture's
  column, left of the panel, and `placeRecent()` (run at the end of
  `renderStage()` and again in the next frame) sets its top margin so it's
  centred on the picture's circle.
- **Bingo moment:** with **Bingo Pop-Up** on (`#sBingoPop`, saved as
  `bingo-caller:bingoPop`, off by default), `announceWinners()` calls
  `showBingoMoment(nos)`; otherwise it shows the toast. It reuses the `#sCard`
  pop-up with a `.bingo` class (confetti, big BINGO!, "Card #N · pattern",
  Back to Calling), so Esc and full-screen handling are the same as the card
  map. Ties name the other cards in the title (`bingoTie`). If auto-call was
  running it pauses (`bingoPaused`) and `hideStageCard()` resumes it. Keyboard
  shortcuts (including F) are ignored while it's open; Esc closes it.
- **New Game:** `newGame()` closes the Controls drawer and redraws the screen.
- **Dark Mode:** `#sDark` (saved as `bingo-caller:stageDark`) toggles
  `.stage.dark`, which swaps the screen's own tokens (`--sface`, `--sline`,
  `--sink`, `--smuted`, `--schip`), dims the scene with a wash, and darkens
  the Controls drawer, Game Setup and every pop-up.

### Voice, shortcuts and small touches

- **No speech engine:** when `speechSynthesis` is missing (an Android app's own
  WebView viewer for a downloaded page), `#voiceBtn` hides, `#speak` is unchecked
  and disabled, and `#speakHint` says it isn't available in this viewer, linking
  to the online caller (`tourHref(repo, 'https:', true)` without `tour.html`); the
  V key flashes the same note instead of flipping the switch (test `no_speech`).
- **Voice settings:** `speechSynthesis.getVoices()` fills the list. **Device
  Default (always works)** (value `''`) is first and is the default: the device's
  own voice always plays, offline too, so the game works even if no voice ever
  loads. Then the voices on the device (`localService` not false): `RECOMMENDED`
  ones in order, other English voices, other languages; `HIDDEN` drops novelty
  and character voices. Streamed voices (`localService === false`, Chrome's
  "Google …" voices) come last in a group labelled "Google Streamed Voices (not
  always available)": when streaming fails the browser silently plays its own
  voice instead, and nothing in the page can detect that. Phones hand the list
  over late and a bit at a time, and iPhones often never fire `voiceschanged`,
  so `fillVoices()` runs on `voiceschanged`, every 250 ms for the first 10 s, on
  the first tap, when the Voice panel opens and on Test Voice; a refill never
  shrinks a list that already loaded, and an unchanged list isn't rebuilt.
  `#voiceNote` says how many voices are on the device and how many are
  streamed. `currentVoice()` takes the chosen voice from a fresh `getVoices()`
  list (some browsers ignore a voice object from an older list); a voice that's
  gone falls back to Device Default, `deviceVoice()`: an English voice on the
  device (not streamed) in the device's own English (`navigator.language`, en-US
  if the device isn't set to English), then any English, each preferring the
  voice marked default, then the recommended ones. Android's Chrome marks the
  first voice in its list (any language) as default, so that flag alone can't be
  trusted. With no English voice: the voice marked default, or none so the
  browser uses its own. The choice, speed and pause are saved under
  `bingo-caller:voice3`; speed and pause carry over from the older keys, the
  voice choice doesn't, so everyone starts on Device Default.
- **Key hints in Controls:** each setting shows its key as a `.kh` chip after its name, and the drawer's
  buttons show theirs (R, Z, Q, E); `aria-hidden`, and hidden on touch screens like every `.kh`. Test
  `controls_keys` presses each key shown and checks it flips that same setting.
- **Keyboard:** one `keydown` handler. It ignores keys while you're typing in
  a field or holding Ctrl, Cmd or Alt, so browser shortcuts still work.
  Letter keys are matched case-free (`lk`) and all sit under the left hand.
  The switch keys go through `flipSwitch(id, name)`, which flips the real
  checkbox and fires its `change` event (so it saves like a click) and shows
  a short note with `flash()` in the `.snack` element. Space calls even when
  a top-bar or tab button has focus (closing Controls or Game Setup hands
  focus back to the Controls button); only a button inside an open menu or pop-up
  (`#sDrawer`, `#info`, `#help`, `#sCard`, `#qrBig`, `#clearAsk`) keeps Space
  for itself.
- **Header scene:** full strength in light mode, faded out at its right edge
  with a CSS `mask-image` (no wash over it, so no hard block edge). In Dark Mode
  every shape is drawn as a light-grey outline with no fill (`fill:none`,
  `stroke:#B9B7C2`, `vector-effect:non-scaling-stroke`); the sky (the shape
  filled with the `sky` gradient) gets no outline, so there's no box.
- **Eye with the panel hidden:** `placeEye()` (run from `placeRecent()`) lines
  the eye up under the last top-bar button: right edges matching, the same
  size, 10 px below the header on phones and 16 px on bigger screens.
- **Short landscape (phone on its side, browser bar showing):** `fitHalo()`
  measures the room left in `#sNow` after the name and fun-fact box (both fixed
  heights that never shrink) and, if the picture's CSS size doesn't fit, sets
  the halo to what does (60 px at least). In landscape the recent-calls chips
  (`--pv`) shrink to match, so the column stays centred on the picture. It runs
  in `renderStage()` and on resize; the size depends only on the screen, so it
  doesn't change from call to call.
- **Hold Undo for New Game:** `#sUndo` starts `holdStart()` on `pointerdown`
  (mouse and pen) or `touchstart` (fingers); after
  `HOLD_MS` (3 s) it opens `setClearAsk(true)`, the same prompt as Q. While
  held, `.holding` runs the `holdfill` animation on its `::after` (a red fill
  across the button) and `flash()` says "Hold for New Game…" after 0.5 s.
  `pointerup` / `pointerleave` / `pointercancel` cancel it; a finished hold
  sets `held`, so the click that follows doesn't also undo. Touch is handled
  separately: phones turn a long press into text selection or a menu and cancel
  the pointer, so `touchstart` calls `preventDefault()` (non-passive). That
  also stops the click, so `touchend` does the short-tap Undo itself and is
  taken too, so no tap lands on the prompt that opened under the finger.
  Sliding off the button (`touchmove`) cancels without undoing; pointer
  events with `pointerType === 'touch'` are ignored so a tap isn't counted twice. The button has
  `touch-action:none`, no text selection and no long-press menu. **Z** uses
  the same `holdStart()`: keydown starts it (`e.repeat` ignored, so a held key
  never repeat-undoes), keyup undoes unless the hold finished, and a window
  `blur` cancels it without undoing.
- **All called: Hold for Reset.** When every picture is called, `renderStage()`
  calls `doneBar(true)`: `.s-bar` gets `.done`, `#sUndo` takes the `primary`
  class (and drops `iconbtn`) while `#sNext` drops it, so each screen size's
  existing primary sizing moves to Undo with no new size rules. The `.done`
  CSS (end of the stylesheet) shows Undo's restart icon and "Hold for Reset /
  Tap to Undo" in fixed green (`#1E7B3A`, `#2E9A4F` in Dark Mode) and makes the
  disabled Call Next a compact white button with light gray text (dark and dim
  in Dark Mode). The hold and tap work exactly as above (the note says "Hold
  for Reset…"); one Undo calls `doneBar(false)` and the normal bar returns at
  the same height. `all_called` checks it.
- **Hold Call Next for Auto-Call:** `#sNext` works the same way with its own
  `nextHoldStart()` / `nextHoldEnd()` and the same touch handling: a tap calls,
  a 3-second hold flips the `#auto` switch (dispatching `change`, so turning it
  on calls straight away and un-pauses), and `flash()` says "Hold for
  Auto-Call…" then "Auto-Call On · Every 6s" / "Auto-Call Off". The second line
  (`.nsub`, "Hold for Auto" / "Hold to Stop", switched by `.autoon` in
  `drawCountdown()`) stacks both texts in one grid cell, and both are shorter
  than "Call Next", so the button is no wider than without it (a phone on its
  side has no room to spare). Space and N ignore key repeat, so holding Space
  calls once.
- **Pop-ups:** the BINGO banner (`.toast`) ignores taps. On tablets, laptops and TVs it is
  see-through and sits top left under the top bar (`--stop`, set on `body`). On phones (upright
  up to 520 px wide, or on its side up to 520 px tall) it is solid and sits inside the top bar,
  over the title and pills and short of the buttons, so it never covers the picture just called
  or the Controls menu (`15-header-polish.css`; `phone_touch` checks it). There is no
  "Called" note any more (the recent-calls column shows what was called).
- **Card bingo map:** `cardView(no)` builds one card's map and verdict;
  `showStageCard()` shows it in the `#sCard` pop-up (from the Cards or Winners
  tab) and refreshes it on every call while it's open.
- **Screen wake lock:** `updateWakeLock()` holds `navigator.wakeLock` in full
  screen, while auto-call is running, or on a player card, and re-acquires it when the
  page becomes visible again (the browser drops it when the screen goes dark).
- **Player cards:** `?play=<set id>&win=…&card=…` switches the page into
  player mode (`startPlayer()`, `body.player` hides the caller). The card is
  drawn from the same game data and pictures as the PDFs (`G.cards`, the
  set's `fonts`, `colors`, `header`, `labels`, and the header scene
  `(card - 1) % scenes`). Marks live in `localStorage`
  (`bingo-player:<set id>:<card>`, as `{marks, at}`); marks older than
  `STALE_MS`, or saved as a bare array before they carried a time, load as an
  empty card, and `playerFreshIfOld()` clears them when a card left open comes
  back into view. `playerEval()` checks them against
  the win conditions from the link. The caller's QR code comes from
  `engine/qr.js`, a small offline QR generator (byte mode, level M).
- **Player layout:** `PL.slots` holds one or two cards (`{no, marks, at, won}`;
  card numbers saved under `bingo-player:card:` and `bingo-player:card2:`),
  drawn by `cardHtml()` into `#pCard` / `#pCard2` (`data-slot`). `PL.cur` is the
  card shown upright: `.player.two[data-cur]` hides the other, and the two card
  buttons become tabs (`.cur`). Sideways (`orientation:landscape`) the section is
  a grid: `.p-side` (card buttons, win rule, Options, BINGO, note) on the left,
  `.p-cards` filling the rest; upright `.p-side` is `display:contents` and
  `order` puts the top bar, card, BINGO and note in a column. `fitPlayer()`
  sizes the cards sideways: a card's sizes are in `cqw`, so it measures the
  height at 300px wide and scales to fit the height (and the width, per card),
  then corrects once for fixed borders. It runs on every render, resize and
  full-screen change. **Card Options** (`#pMenu`, `setPMenu()`): Full Screen
  on `document.documentElement` (hidden without `fullscreenEnabled`), Add a
  Second Card (`.p-land`, sideways only) or Remove Card #N, **Card Title &
  Picture** (`#pHead`, `bingo-player:head`, adds `.nohead`), Clear Marks (two
  taps, every card). An outside tap or Esc closes it; the click after an
  outside tap is swallowed, so closing the menu never marks a square. The
  sideways grid applies only with `.has-card` (a "That game isn't here"
  message stays centred), the shorter sideways header is scoped to `.player`,
  and `fitPlayer()` runs again on `document.fonts.ready`. The caller's key
  handler (F, Esc) returns early on a player card. **Double tap to
  unmark:** `playerTap()` marks on a tap; on a marked square it waits for a
  second tap on the same square within 450 ms, otherwise it flashes the note
  (`.nudge`). Cells use `touch-action:manipulation`, so a double tap doesn't
  zoom. Note: `body` carries the `player` class too, so section-only rules use
  `section.player` or `body.player .player`. `player` and `player_layout`
  check it.
- **Fun facts:** `G.facts[name]` is a list; `factFor()` shows item
  `factRound % length`. `factRound` is saved with the set's calls and goes up
  by one with every New game.
- **Pictures per art style:** each theme's pictures are stored per finish, plus
  the drawing style for themes drawn several ways (`themes[slug].art[key]`, key
  `color` or `ball/color`: `art_key()` in Python, `artKey(g)` in the page), and
  `themeArt(g)` picks the game's own, so two sets of one theme in different
  styles each look like their PDFs even though their pictures share names.
- **Game Setup panel** (`#info`, the gear under Controls' close button or the last button in Game Settings): the theme
  gallery (library page only; `renderPick()`, redrawn by every `load()`). `#themeSel` / `#setSel` stay as hidden
  selects and the one source of truth; `#gal` has a `.gtile` per theme (`themeThumb()`: the theme block's `thumb`,
  drawn by `_theme_block()` from `theme.json` `thumb`, else the first picture) and `#setBox` the chosen theme's
  sets: `.gone` for a single set, `.gcard` per style when each style has one size, else a `.gsrow` per style with
  a `.gchip` per picture count (`picsOf()`, `lenWord()`: 8 or fewer per letter Quick, 12 or fewer Medium, else
  Full). Names come from `game_data()`'s `set_name` / `set_note` (the preset's `name` / `note`); a built-in set
  without one uses the theme's name, an opened one its label, tagged "Opened". Two sets of one style and size show
  their card counts. The pressed chip is tinted with dark text (white on a light theme colour is unreadable).
  The start screen's picture is the loaded set's own drawing of `thumb_name`. A tile calls `pickTheme()`, which reopens the set last used in that theme (`bingo-caller:themeSet:<theme>`, saved by
  `load()`); a chip or card calls `load()`; focus goes back to the redrawn button. Then
  "Use as an app" (online caller only), printing, make-your-own and about.
  It no longer opens by itself on a first visit: the start screen names the game and has **Change**.
- **Which game opens** (library page): `?theme=` a set id, `slug/preset` or `slug` (`linkGame()`: the exact
  set, else that theme's set last used here if it fits, else its biggest; an unknown style still opens the
  theme), then `bingo-caller:last`, then `DATA.featured`: `by_month[month]`
  or `otherwise`, set ids resolved at build time by `resolve_featured()` / `pick_featured()` in `engine/library_index.py`
  from `library/featured.json` (a theme or theme/preset; the biggest matching set). `?theme` is removed from
  the address after it's used. The month's automatic game sets `autoPick`, so `load()` doesn't save it as
  `bingo-caller:last` (or `themeSet`); a choice, a link, or `save()` with at least one call does. **Copy Link
  to This Game** (`#gameLinkRow` under the set note, `gameLink()`) copies `playerBase()?theme=<set id>` (just
  the theme when it has one set). `copyText()` is shared with
  Player Cards' Copy Link and falls back to the textarea copy if the clipboard API refuses or takes over 1.5 s.
  All three panels share one type scale (the "Game Setup: one type scale" CSS):
  panel title 17px, section header (`h2`, and a fold's `summary .st`) 15px,
  subheader (`h3`) 13px bold, body (`.note`) 13px muted with bold words in ink.
  Folds use `details` with the arrow on the right, like Controls. The terminal
  command (`#cmdEx`) is built as one `span` per word so it wraps only between words.
- **Screen readers:** a visually hidden `aria-live` region announces each
  call, and board tiles report `aria-pressed`.
- **Small text in letter colours:** uses `tc(L)`, the letter colour mixed
  with 22% black, so the gold N stays readable at small sizes.
- **Phones (≤600 px):** a fixed bottom bar with Call Next, ⏸ / ▶ and Undo, and the
  board switches to a compact picture-over-name layout. The top bar drops the
  scene and set name and shows the pills on their own row.

### Look and feel

The look is one small design system, written as a "premium layer" of CSS at
the end of the stylesheet (after the older rules, so it wins). Changing a
token or a button kind changes every screen.

- **The colour table:** every colour the styles use is one row of
  `src/styles/00-colours.css`, named by family and lightness (`--grey-13` is
  nearly black, `--grey-96` nearly white; `-a45` means 45% solid). Rules use
  the names (`var(--grey-13)`), or a job name that points at one (`--ink`,
  `--sface`), and never write a colour themselves: `tests/check.py`
  (`colour_table()`) fails a colour written in any other style file (hex,
  `rgb()`, `hsl()` and the like, or a colour word), a row that isn't
  `#RRGGBB` or `rgba(r,g,b,a)`, the same colour in two rows, a row nothing
  uses, and a `var(--name)` that nothing sets; it carries its own list of
  lines that must and must not be caught. Rows are named by what the colour
  is and shared by unrelated rules, so recolouring one thing means pointing
  its rule at another row, not editing a row. The table covers the style
  files; the script and markup still write a few colours of their own. A
  theme's own colours (`--outer`, `--inner`, the letter colours) are set by
  the script when a game loads.
- **Tokens** (`:root`): ground `--bg` #F6F5F2, cards `--surface` white,
  lines `--line` / `--line2`, text `--ink` and `--muted`, chips `--chip`, and
  the theme's own colors (`--inner` green, `--outer` red, letter colors).
- **Readable theme colors:** a theme's colors are picked for its printed
  cards, and some are too pale for text on a screen (white on Standard
  Bingo's gold was 1.8 to 1). When a game loads, `deepen()` leaves a color
  alone if it already reads and otherwise mixes in just enough black to
  reach 4.5 to 1 (`TEXT_MIN`), and `load()` sets four more tokens:
  `--inner-deep` and `--outer-deep` (a background under white text, or text
  on white: Call Next, armed two-tap buttons, winning cards, Game Setup
  links), `--outer-ink` (text on a chip: Winners tab card numbers) and
  `--subtitle-ink` (the subtitle on the header's pale band). Christmas's
  colors already read, so it looks as before. Never put white text on
  `--inner` / `--outer`, or use them as text color: use these tokens. Printed
  cards keep the theme's exact colors. The `readable` test judges every
  color scheme in the library.
- **Fonts:** Inter for everything you read or tap, Lora for titles and
  Bitter for B‑I‑N‑G‑O letters, all from Google Fonts so they look the same on
  every device. Labels are in Title Case everywhere.
- **Buttons come in four kinds**, all weight 600 with the same focus ring
  (`0 0 0 3px #fff, 0 0 0 5px #2E6DA4`):
  - `primary`: solid green, one per screen (Call Next, Back to Calling).
  - default: white with a 1px line.
  - `warn`: outlined red (New Game, Clear Marks), solid red to confirm.
  - icon (`round`, `iconbtn`): bordered squares.
  Key hints (`.kh`: Space, Z, Q) only show with a keyboard.
- **Switches:** on/off settings are `input.switch` checkboxes (still real
  checkboxes, so labels, keyboard and saved state work as before) inside
  `.srow` rows with a name and a hint.
- **Pattern tiles** (`.ptile`): the Win With checkboxes drawn as tiles; the
  selected look uses `:has(input:checked)`: a green border and pattern on a
  light-green tile (`#1E7B3A` on `#E7F4EA`; Dark Mode `#45B064` on
  `#17301F`), the same in every theme.
- **Faint checks:** called squares (master board, Called board, card maps,
  player cards) get their letter's tint plus a large check at 22% opacity
  behind the picture, a CSS mask (`--ck`) in the letter's color.
- **Master board, called and not called:** one rule on every screen and in both modes
  (`08-design-presenter.css`; `board_look` checks it). A called square has a 2px ring in its
  letter's colour (`--ring`); a picture not called yet is at 50% with its colour kept. On the
  board with names the latest call's ring is 4px (`.t.last`). Board pictures without names are
  small (about 27px), so their outline is drawn at 4.2 instead of 2.5. In Dark Mode a called
  picture gets a pale sticker edge from an SVG filter in the page (`#stickerEdge`,
  `#stickerEdgeWide` in `caller-call-area.html`), because the drawings' dark outline sinks into
  a dark tile; if a browser can't draw the filter the picture simply shows without the edge. The card
  grid's star is a mask too (`--star`).
- **Icons:** buttons use small line icons (`UI_ICONS` in `engine/caller.py`)
  drawn as inline SVG in the text colour, instead of emoji. Emoji draw
  differently on every device, and some show them as empty boxes.

### Installable app (`engine/app_files.py`, `engine/offline_worker.js`)

The library caller (`index.html`) works as an installable web app:
- **`manifest.webmanifest`:** gives it a name, colours and icons, so browsers
  offer **Install** and phones offer **Add to Home Screen**.
- **`sw.js`, a service worker:**
  - caches the page and its icons (its cache name is a hash of `index.html`
    plus the How It Works page and its pictures);
  - fetches every page fresh when online with `cache: 'no-cache'`
    (`freshPage()`): GitHub Pages marks every file fresh for 10 minutes
    (`max-age=600`, which can't be changed), so a plain fetch could hand back
    the old version right after a merge. With `no-cache` the browser checks
    with GitHub each time; an unchanged page is a small 304 reply. Offline, or
    when the network takes longer than 4 s (`PAGE_WAIT`), it serves the last
    saved copy, so a party never waits; a page never opened before falls back
    to `index.html`. It is registered with `updateViaCache: 'none'`, so a new
    `sw.js` is noticed at once;
  - caches PDFs, game files, fonts and the How It Works page and pictures the
    first time they're opened (never on install: every guest phone installs it).

  Its cache name includes a hash of `index.html`, so every rebuild replaces
  the old cache. `tests/sw_check.js` runs it in Node with a fake network and
  cache (fresh pages, offline, a stalled network, redirects).
- **App version:** `app_version()` in `engine/version.py` hashes `engine/caller.py`,
  `engine/qr.js` and the joined page source (`src/`, in `src/order.txt`'s order)
  into a 7-character id, shown in Game Setup's Source line
  ("app version ada1da4"). It changes only when the app's code changes, so you
  can tell whether a refresh brought a new version. Settings and the game in
  progress live in `localStorage`, which updates never touch.
- **`app/`:** the app icon (a bingo ball with a slab-serif B) as SVG, plus
  PNGs at 192, 512 and 180 px (Apple), and a full-bleed "maskable" version
  that phones crop to circles or rounded squares.
- **Where it's active:** only on `https://` or `localhost`. Single-set
  `caller.html` pages and artifacts aren't installable.

### Automatic checks (`tests/check.py`, `.github/workflows/library.yml`)

`tests/check.py` runs everything in two tiers, printing one line when all
passes: the fast check (default) checks `src/` against `src/order.txt`,
rebuilds the generated files, parses every Python file as Python 3.9 and the
page's JavaScript with Node (a syntax error is reported with its file and
line in `src/`), runs the library check and a few quick browser tests; `full` runs every browser test,
the QR decoding and the offline-worker check too. The browser tests
(`tests/run_ui.py` + `tests/ui_driver.js`) run in one headless Chrome over the
DevTools protocol: each test and size in a fresh browser context, with a page
of exactly that size, on Chrome's virtual clock, several at once.

The library check (`tests/check_library.py`) loads every theme and draws every
picture. For each saved set it rebuilds the cards from `settings.json` and
compares them with the set's `cards.json`, the record of what was printed. If
they differ, the printed cards would no longer match the caller, so the pull
request fails. The
workflow runs the full check on pull requests, and after a merge it commits
the rebuilt files (branches don't commit them).

The static part of the check also holds the built pages to a size limit
(`PAGE_LIMIT` for `index.html`, `SET_PAGE_LIMIT` for a set's `caller.html`, at
the top of `tests/check.py`: every guest phone downloads the page, so going
over is a decision to make, not a surprise) and confirms the data built into
`index.html` joins up (`page_data()`: every saved set finds its pictures in
its own drawing style, its header scenes, and every card square in its
letter's column).

Every browser test also fails on a script error anywhere on the page:
`tests/run_ui.py` adds a small recorder (`ERROR_CATCHER`) ahead of the page's
own script, and `runTest()` in `tests/ui/harness.js` turns anything it caught
into a failed check, "the page ran without script errors". The `readable`
test measures text contrast in light and Dark Mode, in every colour scheme in
the library, on the start screen, each tab, Controls and Game Setup (text and buttons in
a theme's own colors included); `saved_damaged` starts the page with every
saved setting holding the wrong kind of value.

`tests/snapshot.py` is for changes meant to leave output alone: it renders
every saved set's sheets (HTML and printed PDF) and the caller in fixed
states, and compares two captures pixel for pixel.

## 7. Options

See the table in the main README (or run `python3 generate.py build --help`).

**Difficulty notes:** more pictures per letter means more pictures in the game
that a given card doesn't have, so games last longer.

| Pictures per letter | Share of the called pictures on any one card |
|---|---|
| 7 | ~70% |
| 8 | ~60% |
| 12 | ~40% |
| 15 (full 75-ball bingo) | ~33% |

## 8. Extending it

- **New theme:** run `python3 generate.py new-theme easter --name "Easter"`.
  This creates a pack with templates. Then:
  - Fill in `drawing.style` and a palette.
  - Draw the icons. You need only `5 × pictures per letter`, e.g. 40 for 8 per letter.
  - List them in a preset.
  - Run `build --theme easter --sample`.
- **New icon:** add `ICONS["Name"] = f'''...'''` (or `I["Name"]` in the Christmas
  pack) using the theme's palette, drawn back to front. Keep it readable at 0.6".
- **One theme, several drawing styles:** in `icons.py` define
  `STYLES = {"plain": {...}, "ball": {...}}` with the same names in each, set
  `ICONS` to the default one, and give each preset a `"style"`. Ids inside a
  picture (clip paths) must include the style so two styles never clash.
- **Keep PDFs small:** Chrome turns `stroke-dasharray` and `opacity` inside
  pictures into heavy PDF content (a dotted ring made a 30-card set 14 MB instead
  of 3.4 MB). Use solid strokes and pre-mixed tints instead.
- **New scene:** a function returning SVG on a 500×188 canvas. Keep the
  middle third clear and the colors pale, then add it to `SCENES` and to
  `theme.json` → `scenes`.
- **Save a set:** add `--save-as YYYY-MM-DD-description` to `build`, then commit
  the new `generations/` folder so the set lives in the library.

## 9. Requirements

- **Python 3.9+.** No extra packages are needed.
- **Google Chrome or Chromium,** to make the PDFs (`engine/pdf.py` also tries
  Playwright). If you don't have it, run
  `--html-only` and use Print → Save as PDF in Chrome, turning on
  "Background graphics".
- **Fonts:** nothing to install. The fonts the sheets use are in `fonts/`, one
  row per face in `engine/fonts.py` (Archivo Black, Bitter, Fira Sans, Lora,
  Poppins, TeX Gyre Chorus for "Merry Christmas", DejaVu Sans for the
  scissors; Inter is there for the caller's tests). `_doc()` in
  `engine/pages.py` builds every family the page names into the page as
  `@font-face` rules, the fit-the-text script waits until they have loaded,
  and `engine/pdf.py` prints only after that (`--virtual-time-budget`). A
  look or picture whose first-choice font has no row stops the build
  (`unknown_families()`), and `tests/check_library.py` fails it. The `print`
  check in `tests/run_ui.py` opens a sample sheet and confirms its fonts
  loaded and its text was fitted after them. The live caller still loads its fonts
  from Google Fonts; the browser tests swap that link for the same faces from
  the repo (`repo_fonts()` and `LIVE_FACES` in `tests/run_ui.py`), run Chrome
  with every outside address blocked, and every test checks "the page asked no outside service for
  anything".

## How It Works page (`tour.html`)

A hand-written page at the repo root (not generated), served by GitHub Pages beside the online
caller: `https://bh-automates.github.io/BingoGenerator/tour.html`. It tells the story in sections
(Three steps to BINGO: Open, Scan, Hold → Then just play → the big screen → Fits every screen →
Play it your way → Any theme, or your own → Play now / Get it on GitHub). Its pictures are in
`tour/` (WebP screenshots from the app framed as devices, two PNG QR codes); the CSS is in the page,
the only outside file is the Google Fonts link (it falls back to system fonts).

- **The link:** Game Setup → About These Games has **How It Works** (`#tourLink`), opening in a new
  tab. Online, its address is worked out from `source.repo` (`github.com/OWNER/REPO` →
  `OWNER.github.io/REPO/tour.html`; a user-site repo `OWNER.github.io` → its root), so a fork's
  button points at its own Pages site (the page's own text and QR codes still name this repo). In a
  downloaded copy (`file:`) it opens the `tour.html` beside it: `tour.html` from the library page,
  `../../../../tour.html` from a set's `caller.html`. `tour_link` checks it.
- **Share This Bingo:** under How It Works, a small QR code (`#appQr`) with **Show Big**, **Copy
  Link** and **Share** (`#appBig`, `#appCopy`, `#appShare`; Share only where the browser has
  `navigator.share`). The link is `appLink()` (`src/6-pages/game-setup-about.js`): the online
  caller's front page, `tourHref(repo, 'https:', true)` without `tour.html`, the same from a
  downloaded copy or a set's own `caller.html`, so whoever scans it gets every game. It is for
  another host, not for players (they use Player Cards). Show Big reuses the player QR pop-up:
  `showQrBig(true, 'app')` swaps the code and the three lines of words (`#qrBigT`, `#qrBigP`,
  `#qrBigSub`); **R** still opens the player code. `tour_link` checks it, and `qr` decodes the link.
- **Offline:** the tour is NOT in the worker's install list, because every guest phone that scans
  the player QR code installs the worker. The worker saves the page and its pictures the first time
  the tour is opened (pages network-first, pictures cache-first), and `tour_bytes()` folds them into
  the cache name so a changed picture is fetched again. `sw_check.js` checks both.
- **Checks:** `tests/check.py` (`tour_page()`) fails if the page uses a file that isn't there, if a
  file in `tour/` isn't used, or if an image has no alt text.
- **Updating pictures:** they are copies of real screens; when the app changes, retake them at the
  same sizes and keep the file names (or update the page and the check catches strays).
