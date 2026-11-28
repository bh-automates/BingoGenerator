# BingoGenerator

Printable **picture bingo** for any theme. One command makes:

- **Bingo cards:** 2 per letter-size sheet with a cut line. Every card is different.
- **Caller's master sheet:** every picture grouped by B‑I‑N‑G‑O, with checkboxes.
- **Calling cards:** cut apart and draw from a hat. They line up over the master sheet, are tinted by letter, and come with pre-checked boxes.
- **Caller app:** a web page that runs the game. It has random calls (button, spacebar or auto-timer), calls read aloud ("B" … pause … "Bells"), the theme's header scenes (the next one each new game), the master board with every call marked (or click to mark by hand), history, undo, and a card checker. There are two versions:
  - **`index.html`** (repo home page): the **library caller**, with every saved set built in. Pick a theme, then a saved set, or use **Open game file…** to load any set's `game.json`.
  - **`caller.html`** inside each saved set: just that one game.

Themes live in a **library**, so a set made once (pictures, scenes, settings
and finished PDFs) is kept and can be reprinted or remixed without redrawing
anything.

## Quick start

Needs Python 3.9+ and Google Chrome (or Chromium). No other installs.

```bash
python3 generate.py list                                  # themes, presets, saved sets
python3 generate.py build --theme christmas --sample      # 1 sheet + legend to preview
python3 generate.py build --theme christmas --cards 40    # full set -> output/christmas/
python3 generate.py build --config library/christmas/generations/2026-11-27-christ-centered-30-cards/settings.json
                                                          # rebuild a saved set exactly
python3 generate.py export --theme christmas              # shareable zip -> dist/
python3 generate.py caller --config library/christmas/generations/<set>/settings.json  # (re)make a set's caller app
python3 generate.py index                                 # rebuild library/index.json, svg/ files, every caller.html, index.html
python3 generate.py new-theme easter --name "Easter"      # start a new theme pack
```

## Options (`build --help`)

| Option | Values | Default |
|---|---|---|
| `--theme`, `--preset` | a folder in `library/`; a named picture list inside it | (required); theme's default |
| `--orientation` | `landscape` (tall cards, square cells, name under picture) · `portrait` (wide cards) | landscape |
| `--finish` | `color` · `pastel` · `grayscale` · `coloring` (coloring page) · `sketch` (hand-drawn wobble) | color |
| `--per-letter` | difficulty: 5–15 pictures per letter (7–8 quick, 9–12 standard, 13–15 full bingo; 15 = 75-ball) | 8 |
| `--cards` | how many cards | 30 |
| `--header / --no-header` | title on each card | on |
| `--header-picture / --no-header-picture` | light scene behind the title | on |
| `--fix-letters / --no-fix-letters` | a picture starting with B/I/N/G/O goes in that column | on |
| `--alpha / --no-alpha` | A–Z column plan, left to right, A–Z within each column (off = random) | on |
| `--labels / --no-labels` | names on cards (off = pictures only) | on |
| `--free-space / --no-free-space` | FREE center square | on |
| `--title --subtitle --free-top --free-bottom` | card text | from the theme (if unset: theme name + "Picture Bingo", and plain "FREE") |
| `--card-seed` | change to get a new set of cards with the same plan | 1225 |
| `--save-as NAME` | keep this run in `library/<theme>/generations/NAME/` | — |
| `--sample` | 1 sheet of cards + legend | — |

## How it's organized

```
generate.py            command line: list / build / export / new-theme / caller / index
index.html             the online caller (library of every saved set) - installable app
manifest.webmanifest, sw.js, app/   install-as-app files (icon, offline support)
tests/check_library.py checks every theme and saved set (runs on every pull request)
.github/workflows/     automatic checks and rebuilds
bingo.json             this repo's GitHub address (used for links in the caller app)
engine/                generic - knows nothing about any theme
  svgkit.py            shared drawing helpers, outline wrapper, finishes
  theme.py             loads a theme pack from library/
  planner.py           B-I-N-G-O column plan + unique random cards
  pages.py             HTML/CSS layouts (landscape, portrait, legend)
  pdf.py               headless Chrome -> PDF
library/
  christmas/           a theme pack
    theme.json         name, text, colors, drawing-style notes, scenes, presets
    icons.py           the pictures (SVG code)
    scenes.py          header landscapes
    svg/               every picture as its own .svg file (made by `index`)
    generations/       saved sets: settings.json, game.json, cards.pdf, caller_legend.pdf, caller.html
  index.json           the database: every theme's words (+ letter, svg path), presets, saved sets
skill/picture-bingo-generator/SKILL.md   the Claude skill that drives all this
docs/WALKTHROUGH.md    how the code works, step by step
```

## Theme library

| Theme | Pictures | Presets | Scenes | Saved sets |
|---|---|---|---|---|
| `christmas` | 60 | `christ-centered`, `classic`, `nativity` | hills, forest, village, bethlehem, pond | `2026-11-27-christ-centered-30-cards`, `2026-11-27-classic-winter-30-cards` |

To add a theme, either ask Claude (with the skill) to make one or run `new-theme`
and draw the icons yourself. See `docs/WALKTHROUGH.md`.

## The database

- **`library/index.json`:** lists every theme with its words, which letter each word anchors (if any), the path to each picture's `.svg` file, its presets, and every saved set with its column plan and file paths.
- **`game.json`** in each saved set: the full game. It has the column plan, all 25 squares of every card (`null` = FREE), and the pictures and header scenes themselves (`assets`). It's self-contained: any caller page can open it with **Open game file…**, even for a theme the page has never seen.

Both are rebuilt automatically when a set is saved with `--save-as`.

## Using the caller app

**Install it as an app:** on the online caller (GitHub Pages), Chrome and Edge show an **Install app** button in **⚙ Game setup**, or use the browser menu's **Install**. On iPhone or iPad, tap **Share → Add to Home Screen**. It then opens full-screen from its own icon and works offline. Sets and PDFs you've opened stay available without internet.

- Open **`index.html`** (all saved sets; pick one under ⚙ Game setup) or a set's own **`caller.html`** in any browser. Both work offline; everything is inside the file.
- **Spacebar** calls the next picture. **Auto-call** calls on a timer: 6 seconds by default, adjustable from 3 to 15.
- **The left column** is grouped into cards:
  - **Now calling:** the current picture, a big **Call next**, and an icon-only **⏸ / ▶** button that pauses or resumes auto-call without unticking it (greyed out while Auto-call is off).
  - **Call settings:** Auto-call and its timer, Read calls aloud, Voice, and **Show a fun fact in presenter mode**.
  - **Game settings:** **Win with** (Line, Four Corners, X, Plus, Picture Frame, Cover All; each with a small picture of its pattern), Chime and banner, Undo last call and New game.
  - **Called so far**, then **Check a card** (All cards, Winners, and the card checker).
- **Voice** (next to Read calls aloud) opens voice settings: the voice, the speed, and the pause between the letter and the picture name. **Test voice** plays a sample, and your choices are remembered. The list is curated for clear calling:
  - **Recommended (clear):** Google US English, Samantha, Tessa and Daniel. The first one your device has is the default.
  - **Other English voices** and **Other languages** follow.
  - **Hidden:** novelty and character voices (Sandy, Rocko, Grandma, Grandpa, Flo, Eddy, Bubbles, Zarvox…).
  - To change which voices are recommended or hidden, edit the `RECOMMENDED` and `HIDDEN` lists in `engine/caller.py`.
- **Collapsible sections:** click the small triangle next to **Call settings**, **Game settings**, **Called so far**, **Check a card**, **All cards**, **Winners, in order** or **Master board** to collapse or expand it. Each one remembers its state.
- **Keyboard** (the **?** button shows on laptops and desktops, in the normal view and in presenter mode's header; it's hidden on phones and tablets): **Space** or **N** calls, **Z** undoes, **P** pauses or resumes auto-call, **Q** starts a new game (it asks first: press **Q** again or click **Clear Boards**; × or Esc cancels), **Esc** closes whatever pop-up is open (card map, QR code, Clear the boards, shortcuts, Controls) and only exits presenter mode when nothing is open, **F** opens presenter mode, **I** opens Game setup, and **?** lists them all.
- **↶ Undo** sits next to Call next and ⏸ / ▶ in every view. After each call a small see-through note, "Called **B** Bells", shows for a few seconds; in portrait it sits top right and the BINGO banner top left, and in landscape presenter mode both sit top left.
- **On phones:** the call count sits under the title, and the top row is just **?**, Presenter and the gear. **Call next**, ⏸ / ▶ and Undo stay pinned to the bottom of the screen, and the board switches to a compact picture-over-name layout.
- The browser tab shows the current call (e.g. "B · Bells — Christmas Picture Bingo"), and each call is announced to screen readers.
- **Read calls aloud** says the letter's name ("bee", not "capital B"), pauses half a second, then says the picture name as normal words.
- **Presenter** (or press **F**) opens a full-screen view for a TV or projector. It shows a giant current picture, the letter and name, the last calls, the countdown, and Call next / Pause. **Esc** exits.
  - **Controls** (top right, next to **Exit**) drops down a panel over the screen with the same two groups as the normal view, **Call settings** and **Game settings**, always expanded. Game settings also has a **Show bingo count** checkbox, which turns the "· 16 cards have bingo" part of the count line on or off. Close the drawer with **Controls** again or with the **×** at its top right. These are the actual controls, moved over while presenting, so both views always share one set of settings.
  - **Fun facts:** under the picture name, presenter mode shows a one-line fun fact (or, for faith pictures, a Bible reference). Each picture has five, and every **New game** moves on to the next one, so five rounds in a row never repeat a fact. Facts are never read aloud. Turn them off under **Call settings → Show a fun fact in presenter mode**. They come from `facts` in the theme's `theme.json`.
  - The count line reads "21 of 40 called · 16 cards have bingo". In portrait, and on a phone on its side, it moves up into the header in smaller text to save height.
  - **Call next**, ⏸ / ▶, **↶ Undo** and the countdown sit along the bottom in portrait. In landscape they sit under the picture, so the status panel on the right gets the full height.
  - Under it, four tabs (your choice is remembered):
    - **All cards:** every card number, with bingos lit in red with a ★. Sized to fit the panel, with no scrollbar.
    - **Winners:** each card's first bingo, in order, with ties flagged.
    - **Called:** a mini master board with called pictures checked off, sized to fit. It picks whichever layout gives the biggest pictures: B‑I‑N‑G‑O across the top, B‑I‑N‑G‑O down the side (short, wide screens), or two half-boards side by side (many pictures per letter). In landscape, if the pictures would still be small, the board takes half the screen and the current picture shrinks. Tap any picture to see its letter and name.
    - **Eye:** shows or hides this panel.
    - Tap a card number (All cards) or a winner (Winners) to pop up that card's bingo map, kept up to date as calls come in. Close it with **×**, **Esc**, or a tap outside it.
  - **Portrait or landscape:** presenter mode switches layout automatically, including when you rotate a phone or tablet mid-game. In portrait, the big call sits on top with the status panel below, and the bottom bar uses two rows (Call next, ⏸ / ▶ and Undo, then the countdown). In landscape, the controls sit under the picture and the status panel runs the full height on the right; on short screens like a phone on its side, everything tightens further.
  - While a tab is showing, "Last called" shrinks to the last 3. The Called tab hides it entirely, since the board already shows every call.
- While **Auto-call** is on, a **countdown bar** shows the seconds until the next call. It turns amber with "Auto-call paused" while paused.
- **Winners, in order** (inside Check a card) lists each card's first bingo, with the call number and how it won (Line, Four Corners, X, Plus, Picture Frame, Cover All), and flags **ties** on the same call. Click an entry to check that card. It's worked out from the call order, so it stays correct after an Undo or a change of win conditions.
- **Chime and banner:** when a call gives a card a new bingo, a short chime plays and a banner shows "BINGO! Card 12 — Line". You can turn this off.
- **Theme** and **Version** live in **⚙ Game setup**. In the library caller they're dropdowns; a set's own `caller.html` just names its set. The **Source** line (under About these games) links to this repo and shows when the built-in library was last updated.
- **The header** shows the theme's scenes and moves to the next one with each **New game**.
- **⚙ Game setup** (top right; just the gear on phones) opens a panel, so the calling screen stays clean. It opens by itself the first time you use the app. **Theme** and **Version** pick the set that matches your printed cards; each set keeps its own calls. On the online caller, **Use as an app** has the Install app button and the iPhone/iPad steps. **Print this set** has buttons for the selected version's **Bingo cards (PDF)** and **Caller sheets (PDF)**, plus a link to its folder on GitHub. On GitHub Pages or in a downloaded copy of the repo, the buttons open the files next to the page. Anywhere else, they open the files on GitHub.
- **Click any picture** on the board to mark or unmark it by hand.
- **New game** needs two taps, so it isn't cleared by accident: the first turns it into a red **Clear Boards?** (same size, so nothing moves), and a second tap within 3 seconds clears.
- **Pause button colors:** yellow while paused. With a mouse, hovering shows what a click will do: red to pause, green to resume.
- **Screen stays awake** while presenting or auto-calling, where the browser supports it (Chrome, Edge, Safari 16.4+). Browsers pause a page when the screen goes dark, so this is what keeps auto-call going. If the screen does go dark, presenter mode stays open; tap once to get full screen back.
- **Check a card:** first choose the win conditions under **Game settings → Win with**: **Line** (any row, column or diagonal; on by default), **Four Corners**, **X** (both diagonals), **Plus** (middle row and column), **Picture Frame** (the outside edge) and/or **Cover All** (every square). Tick several to let any of them win. Then type the number printed on the card (e.g. Card #7). It shows that card with its marks, highlights the winning squares, and names each condition met. FREE counts as marked, and your choices are remembered. Close the card with its **×**, or tap the same card number again.
- **All cards grid:** every card number in the set. After each call, cards with a bingo (under the ticked conditions) turn red with a ★, and new winners pulse briefly. A count shows how many cards are winning. Click any number to check that card.
- The game survives a page refresh in the same browser.
- **Optional:** turn on **GitHub Pages** (repo Settings → Pages → Deploy from branch `main`). The library caller is then at `https://bh-automates.github.io/BingoGenerator/`, and each set's own caller at `.../library/<theme>/generations/<set>/caller.html`. This only works if the repo is public or your plan allows Pages for private repos.

## Player cards (digital)

Players can play on their own phones instead of (or alongside) paper cards.

- **Caller:** open **⚙ Game setup → Player cards**. Players scan the QR code, or you send them the link (**Copy link**, or **Share** on phones). **Show big** fills the screen with the QR code; in presenter mode, **Controls → Player cards QR code** does the same, so the room can scan it from the TV.
- **Player:** the link opens just their card, with no caller controls. They pick their card number (the number on a printed card, or one the caller hands out) or tap **Random card**. Card #7 on a phone is exactly printed card #7: same pictures, same squares, same header scene and colors, in the set's art style.
- They tap pictures as you call them (tap again to unmark). When the marks make a bingo under your **Win with** choices (sent in the link), the phone shows **BINGO! Show card #7 to the caller** and buzzes. You confirm it with **Check a card** as usual.
- Marks are saved on the player's phone, so a refresh doesn't lose them. **Clear marks** (two taps) starts a new game. The screen stays awake while the card is open.
- Phones don't sync with the caller: players mark their own cards, as on paper. Two players can pick the same number, so hand out numbers if that matters.
- Player links work for sets built into the online caller (GitHub Pages), not sets opened from a file. The link format is `…/BingoGenerator/?play=<theme>%2F<set>&win=line,corners,cover`, plus optional `&card=7`.

## Sharing

- **People who just want to play:** send the PDFs in a generation folder.
- **People who want to make their own cards without Claude:** run
  `python3 generate.py export --theme <slug> [--generation <name>]`. You get a
  zip with the engine, that one theme and its saved sets, plus a `RUN_ME.md`.
- **Claude users:** upload `skill/picture-bingo-generator.zip` in Claude (**Customize → Skills → + → Create skill → Upload a skill**; **Code execution and file creation** must be on in **Settings → Capabilities**), then ask Claude for a set. The zip is rebuilt by `generate.py index`. It
  pulls this repo, runs the setup interview, and saves new themes back here.

## Automatic checks and rebuilds

A GitHub workflow (`.github/workflows/library.yml`) runs on every pull request and every merge to `main`:
- **Pull requests:** `tests/check_library.py` confirms every picture draws and every saved set still rebuilds to exactly the cards that were printed. Then the caller is built and `tests/run_ui.py` runs about 180 browser checks in headless Chrome: presenter layouts at seven screen sizes, every pop-up and Esc case, keyboard shortcuts, win patterns, fun-fact rounds, player cards (matching printed cards square for square) and QR codes. A failing check blocks the merge.
- **After a merge:** the same checks run, then `generate.py index` rebuilds the library index, every caller page, the online caller, the app files and the skill zip, and commits them. New sets appear on GitHub Pages without anyone running anything.

If the rebuild can't push, set **Settings → Actions → General → Workflow permissions** to **Read and write**.

## Developing

Changing the app or engine? Read **`skill/bingo-dev/SKILL.md`** first: the routine (branch, change, test, look, document), the map of the code, and the rules this project learned the hard way (full screen, Esc, touch, layout, printed cards).

```bash
python3 tests/run_ui.py               # rebuild, then run every browser test
python3 tests/run_ui.py layout esc    # only some tests
python3 tests/run_ui.py --shots       # also save screenshots to tests/ui/shots/
```

Tests live in `tests/ui/*.js` (one file per area); add one for every feature or bug fix. They need Google Chrome or Chromium and Node; the QR check also uses `pip install opencv-python-headless`.

**With Claude:** add `skill/bingo-dev/SKILL.md` as a skill so development follows the same routine. In Claude Code, `.claude/agents/bingo-reviewer.md` adds a reviewer that runs the tests and checks a branch against the rules with fresh eyes, without editing anything (ask: "have the bingo-reviewer review this branch").

## Contributing

Anyone can suggest a new theme or set with a pull request, and only the owner
can merge. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Printing tips

- Print at **Actual size** (not "Fit").
- Print cards in **landscape** when the orientation is landscape.
- Turn on **background graphics** so the calling-card tints print.
