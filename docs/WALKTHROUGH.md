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
settings ─► generate.py ─► engine/theme.py (loads library/<theme>/: icons, scenes, look)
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
- `icons.py` — `ICONS = {"Name": "<svg markup>"}`.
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
  the master sheet. Row height is `min(0.98in, 8.55in / per_letter)`, so 5–15
  rows always fit on one page. From 13 per letter up, the pictures take a
  larger share of each short row and the letters get a little smaller. Calling cards get a light tint with
  `color-mix(in srgb, <letter color> 11%, white)` and a pre-drawn checkmark.
- **Printer-friendly:** everything sits on white. Letter tiles are outlines,
  not solid fills, and the only solid color areas are on the master sheet's
  column headers.

## 6. The caller app and database (`engine/caller.py`, `generate.py index`)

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
- **Source line:** `generate.py` reads `bingo.json` (or else the git remote; see `repo_source()`) and
  stores the repo link and today's date in the page, so anyone holding a
  copy can tell where it came from.
- **Header scenes** go inside a centered banner. **New game** advances
  `sceneIx`, which is saved along with the calls.
- **The card checker** marks each square that's been called (or is FREE),
  then tests the win conditions that are ticked:
  - **Line:** any of the 12 lines (5 rows, 5 columns, 2 diagonals).
  - **Four Corners:** squares 0, 4, 20 and 24.
  - **X:** both diagonals (9 squares).
  - **Plus:** the middle row and middle column (9 squares).
  - **Picture Frame:** the outside edge (16 squares).
  - **Cover All:** all 25 squares.

  The shape patterns live in one `SHAPES` table, shared by the caller's
  `evalCard()` and the player card's `playerEval()`; the player link carries
  them as `win=line,corners,x,plus,frame,cover`. The little pattern pictures
  in Win with come from `PATTERNS` / `pattern_glyph()` in `engine/caller.py`.

  Every square in a winning pattern is highlighted, and the ticked conditions
  are saved in `localStorage`. `evalCard()` holds this logic and is shared by
  the checker and the **All cards** grid. `renderCardGrid()` re-runs it for
  every card after each call (cheap: 30 cards × 12 lines). Cards that just
  became winners get a `new` class that pulses (skipped for people who prefer
  reduced motion). Clicking a number puts it in the checker.
- **State** is saved per game in `localStorage` (in `try/catch`, since some
  viewers block it). That includes which set was open last.
- **Pop-up dialogs** (`confirm`) are blocked in some viewers, so New game uses
  a two-tap confirm instead. The page also forces a light color scheme and
  sets button text colors explicitly; buttons don't inherit text color, so in
  dark mode they could otherwise turn white on white.
- **Open game file…** reads a `game.json` and adds its `assets` pictures
  (creating the theme if the page didn't have it), then puts it in the
  Theme/Version pickers. It works on both the library and single-set pages.
- **`generate.py index`** walks every theme pack. It:
  - writes each picture to `library/<theme>/svg/<word>.svg`;
  - rebuilds every saved set's `game.json` and `caller.html` from its
    `settings.json` (the same seeds give the same cards);
  - writes `library/index.json`;
  - writes the library caller to `index.html`;
  - zips `skill/picture-bingo-generator/` into `skill/picture-bingo-generator.zip`,
    ready to upload to Claude.

### Presenter mode, countdown, winners log

- **Presenter mode:** a full-screen layer (`#stage`) redrawn by `renderStage()`
  on every call. It asks the browser for real full-screen (`requestFullscreen`)
  and quietly carries on if the browser refuses. **F** toggles it and **Esc**
  exits; leaving full-screen also closes it.
- **Presenter controls drawer:** the Controls button sits in the header next
  to Exit, and the drawer drops down over the content (absolute position under
  the header, so it never steals height from the board). Rather than
  duplicating inputs, `setStage(true)` moves the real `#callBody` and
  `#gameBody` (the bodies of the Call settings and Game settings cards) into
  the drawer with `moveIn()`. It leaves a
  placeholder comment where each one was, and `moveBack()` restores them on
  exit. Settings and event listeners never get out of sync.
  Pop-ups (the BINGO banner, the "Called" note, keyboard help and the big
  QR code) are moved inside `#stage` too while presenting, because a
  full-screen element only shows its own descendants.
- **Presenter layouts:** pure CSS media queries, with no separate mode or
  toggle:
  - `(orientation:portrait)` stacks the call over the status panel and splits
    the bottom bar into two rows, and shows the count in the header
    (`#sCountTop`);
  - `(orientation:landscape)` turns `.s-main` into `display:contents` so the
    status panel spans the full height on the right and the call controls
    (`.s-bar`) sit under the picture on the left;
  - `(orientation:landscape) and (max-height:520px)` tightens everything for
    a phone on its side;
  - `(orientation:portrait) and (max-width:520px)` makes Controls and Exit
    icon-only.

  The browser re-applies them on rotation, and the status panel re-fits
  through its `ResizeObserver`.
- **Collapsible sections:** the triangle buttons (`.tog[data-sec]`) toggle a
  section and save its state in `localStorage`. Inside the presenter drawer
  both settings groups are always shown, even if collapsed in the normal view.
- **Presenter side panel:** `renderStageStatus()` draws one of three tabs:
  - every card's status (`evalCard`);
  - the winners log (`winLog`);
  - a mini master board of called pictures. It works out the tile size for
    three layouts (letters across, letters down the side, or two half-boards
    side by side) and uses whichever gives the biggest tiles. In landscape,
    tiles under 34 px add `.wide-board` to the stage, which gives the panel
    48vw and redraws; a window resize starts that choice over. Tapping a tile
    shows its letter and name in `#sTip` for about two seconds.

  It reruns after every call, whenever the win conditions change, and (through
  a `ResizeObserver`) whenever the panel changes size. `fitCells()` tries every
  column count and keeps the one that gives the biggest squares that fit the
  panel, so there's no scrollbar. On very small screens it stops shrinking at
  a readable size and scrolls instead. The eye tab hides the panel.
- **Countdown:** auto-call schedules one call at a time with `setTimeout` and
  records when the next is due (`nextAt`). `drawCountdown()` animates the bar
  with `requestAnimationFrame` until then.
- **Winners log (`winLog()`):** for each card, it notes the call number on
  which each square was called. Each pattern finishes on the latest call
  among its squares, and the card's first win is the earliest of those across
  the ticked patterns. It needs no saved history, so Undo and changing the win
  conditions keep it correct. Same call number = tie.
- **Chime:** two short sine notes made with the Web Audio API, so there's no
  sound file to load. It plays with the banner only when a call creates a new
  winner.
- **Presenter header and start screen:** `showScene()` puts the theme scene in
  the normal top bar's thumbnail and at the left of the presenter header
  (`.sl`; its SVG ids get a `-p` suffix so they don't clash with the
  thumbnail's), under a white wash so the title reads. `renderStageStatus()` writes
  the called / bingos pills into `#sCountTop`. With no calls, `renderStage()`
  draws the start screen (redrawn when Win With changes): the player QR (`QR.svg(playerLink())`), the card
  range and the ticked patterns, and `#sNextL` reads "Call First Picture".
- **Bingo moment:** `announceWinners()` calls `showBingoMoment(no)` while
  presenting (the toast otherwise). It reuses the `#sCard` pop-up with a
  `.bingo` class (confetti, big BINGO!, "Card #N · pattern", Back to Calling),
  so Esc and full-screen handling are the same as the card map. Ties name the other cards in the title (`bingoTie`). If auto-call
  was running it pauses (`bingoPaused`) and `hideStageCard()` resumes it.
  Keyboard shortcuts (including F) are ignored while it's open; Esc closes it.
- **Fun fact box:** `.s-fact` is a fixed box `2.6 × --ffs` tall whenever facts
  are on (even for a picture with no fact). `fitFact()` shrinks the inner
  span half a pixel at a time until it fits; a one-line fact is centered by
  flexbox. It reruns on resize.
- **Bingo Pop-Up switch:** `#sBingoPop` (saved as `bingo-caller:bingoPop`, off by default);
  when off, `announceWinners()` shows the toast in presenter mode too.
- **Exit with the drawer open:** `#sExit` closes the Controls drawer first.
- **New Game while presenting:** `newGame()` closes the Controls drawer, redraws the presenter, asks for
  full screen again if it was dropped, and sets `lastNewGame`; the
  `fullscreenchange` handler ignores a full-screen exit within 2 s of it, so
  clearing the boards never closes presenter mode.
- **Recent calls:** `#sRecent` sits in the same grid cell as
  `#sNow` (`justify-self:end`) with a fixed height equal to the picture's
  circle, so its 5 chips (`.s-pv`, letter-tinted with the letter in a
  corner) never change the row's height. In landscape it sits at the right
  end of the picture's column, left of the panel, and `placeRecent()` sets
  its top margin so it's centred on the picture's circle. `#sPrev` ("Last
  Called" in the panel) is hidden in both.
- **Phones:** below 600 px wide or 520 px tall the header scenes are hidden;
  titles are `nowrap` and shrink with `vw` (tablet portrait left-aligns them); on a phone on its side the Controls drawer is a
  full-height left half.
- **Dark Presenter:** `#sDark` (saved as `bingo-caller:stageDark`) toggles
  `.stage.dark`, which swaps the presenter's own tokens (`--sface`, `--sline`,
  `--sink`, `--smuted`, `--schip`) and dims the header scene with a wash.

### Voice, shortcuts and small touches

- **Voice settings:** `speechSynthesis.getVoices()` fills the list, which is
  curated for clear calling. `RECOMMENDED` voices come first, and the first
  available one is the default. `HIDDEN` drops novelty and character voices.
  The remaining voices are grouped as other English voices and other languages. The list refreshes when the browser reports
  `voiceschanged`, because some browsers load voices late. The chosen voice,
  speed and pause length are saved in `localStorage` and used by `say()`.
- **Keyboard:** one `keydown` handler. It ignores keys while you're typing in
  a field or holding Ctrl, Cmd or Alt, so browser shortcuts still work.
- **Pop-ups:** the "Called B Bells" note (`.snack`, 4.5 s after each call)
  and the BINGO banner (`.toast`) are see-through and ignore taps. Undo is a
  button next to Pause in every view, not part of the note. In portrait the
  banner sits top left and the note top right; in landscape presenter mode
  both stack top left under the header (`--stop`, set on `body`).
- **Card bingo map:** `cardView(no)` builds one card's map and verdict. Check a
  Card shows it in `#checkOut` (closed by its × or by tapping the same number
  again, `clearCheck()`); in presenter mode `showStageCard()` shows it in the
  `#sCard` pop-up and refreshes it on every call while it's open. For a
  winning card, **Show on Presenter** (`#showOnStage`) opens presenter mode and
  the same pop-up.
- **Screen wake lock:** `updateWakeLock()` holds `navigator.wakeLock` while
  presenting or while auto-call is running, and re-acquires it when the page
  becomes visible again (the browser drops it when the screen goes dark).
  Leaving full screen closes presenter mode only if the page didn't just
  change visibility, so a phone screen turning off doesn't exit it; the next
  tap restores full screen. `sessionStorage` reopens presenter mode after a
  reload in the same tab.
- **Player cards:** `?play=<set id>&win=…&card=…` switches the page into
  player mode (`startPlayer()`, `body.player` hides the caller). The card is
  drawn from the same game data and pictures as the PDFs (`G.cards`, the
  set's `fonts`, `colors`, `header`, `labels`, and the header scene
  `(card - 1) % scenes`). Marks live in `localStorage`
  (`bingo-player:<set id>:<card>`), and `playerEval()` checks them against
  the win conditions from the link. The caller's QR code comes from
  `engine/qr.js`, a small offline QR generator (byte mode, level M).
- **Fun facts:** `G.facts[name]` is a list; `factFor()` shows item
  `factRound % length`. `factRound` is saved with the set's calls and goes up
  by one with every New game.
- **Pictures per art style:** each theme's pictures are stored per finish
  (`themes[slug].art[finish]`) and `themeArt(g)` picks the game's own, so two
  sets of one theme in different styles each look like their PDFs.
- **Game Setup panel** (`#info`, the gear button): Theme/Version pickers,
  "Use as an app" (online caller only), printing, make-your-own and about.
  It opens by itself when no set has been picked before
  (`bingo-caller:last` is empty).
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

- **Tokens** (`:root`): ground `--bg` #F6F5F2, cards `--surface` white,
  lines `--line` / `--line2`, text `--ink` and `--muted`, chips `--chip`, and
  the theme's own colors (`--inner` green, `--outer` red, letter colors).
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
  selected look uses `:has(input:checked)`.
- **Faint checks:** called squares (master board, Called board, card maps,
  player cards) get their letter's tint plus a large check at 22% opacity
  behind the picture, a CSS mask (`--ck`) in the letter's color. The card
  grid's star is a mask too (`--star`).
- **Icons:** buttons use small line icons (`UI_ICONS` in `engine/caller.py`)
  drawn as inline SVG in the text colour, instead of emoji. Emoji draw
  differently on every device, and some show them as empty boxes.

### Installable app (`generate.py write_app_files`)

The library caller (`index.html`) works as an installable web app:
- **`manifest.webmanifest`:** gives it a name, colours and icons, so browsers
  offer **Install** and phones offer **Add to Home Screen**.
- **`sw.js`, a service worker:**
  - caches the page and its icons;
  - fetches the page fresh when online (so new sets show up), falling back to
    the cached copy offline;
  - caches PDFs, game files and fonts the first time they're opened.

  Its cache name includes a hash of `index.html`, so every rebuild replaces
  the old cache.
- **`app/`:** the app icon (a bingo ball with a slab-serif B) as SVG, plus
  PNGs at 192, 512 and 180 px (Apple), and a full-bleed "maskable" version
  that phones crop to circles or rounded squares.
- **Where it's active:** only on `https://` or `localhost`. Single-set
  `caller.html` pages and artifacts aren't installable.

### Automatic checks (`tests/check_library.py`, `.github/workflows/library.yml`)

The checker loads every theme and draws every picture. For each saved set it
rebuilds the cards from `settings.json` and compares them with the committed
`game.json`. If they differ, the printed cards would no longer match the
caller, so the pull request fails. The workflow runs it on pull requests, and
after a merge it runs `generate.py index` and commits the rebuilt files.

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
- **Fonts used:** Inter, Lora, Bitter, Fira Sans, Poppins and Archivo Black (all free
  from Google Fonts), plus TeX Gyre Chorus for "Merry Christmas". If a font is
  missing, the browser substitutes a similar one. Install them for the exact
  look.
