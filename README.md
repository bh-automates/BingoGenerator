# BingoGenerator

Printable **picture bingo** for any theme. One command makes:

- **Bingo cards:** 2 per letter-size sheet with a cut line. Every card is different.
- **Caller's master sheet:** every picture grouped by B‑I‑N‑G‑O, with checkboxes.
- **Calling cards:** cut apart and draw from a hat. They line up over the master sheet, are tinted by letter, and come with pre-checked boxes.
- **Caller app:** a web page that runs the game. It has random calls (button, spacebar or auto-timer), calls read aloud ("B" … pause … "Bells"), the theme's header scenes (the next one each new game), the master board with every call marked (or click to mark by hand), history, undo, and a card checker. There are two versions:
  - **`index.html`** (repo home page): the **library caller**, with every saved set built in. Pick a theme, then a saved set, or use **Open Game File…** to load any set's `game.json`.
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
- **`game.json`** in each saved set: the full game. It has the column plan, all 25 squares of every card (`null` = FREE), and the pictures and header scenes themselves (`assets`). It's self-contained: any caller page can open it with **Open Game File…**, even for a theme the page has never seen.

Both are rebuilt automatically when a set is saved with `--save-as`.

## Using the caller app

**Install it as an app:** on the online caller (GitHub Pages), Chrome and Edge show an **Install App** button in **⚙ Game Setup**, or use the browser menu's **Install**. On iPhone or iPad, tap **Share → Add to Home Screen**. It then opens full-screen from its own icon and works offline. Sets and PDFs you've opened stay available without internet.

- Open **`index.html`** (all saved sets; pick one under ⚙ Game Setup) or a set's own **`caller.html`** in any browser. Both work offline; everything is inside the file.
- **One look everywhere:** the Inter font, Title Case labels, white cards on a warm background, one green **Call Next** per screen, switches for on/off settings, and the same buttons, focus ring and spacing in the normal view, presenter mode, pop-ups and on player cards.
- **The top bar** shows the theme's scene, the set's name and size ("Christ centered · 30 cards"), a **18 / 40 called** pill with a progress bar, a red **🏆 7 bingos** pill once anyone has won, and the **?** (keyboard shortcuts), **Presenter** and **Game Setup** buttons. The scene moves to the next one with each **New Game**.
- **Spacebar** calls the next picture. **Auto-Call** calls on a timer: 6 seconds by default. Tap the **Every 6s ▾** chip to pick 4, 6, 8, 10 or 15 seconds, or use the slider (3 to 15).
- **The left column** is grouped into cards:
  - **Now Calling · Call 18:** the current picture on a tile tinted in its letter's color, the letter as a colored badge and the name, a big **Call Next**, an icon-only **⏸ / ▶** that pauses or resumes auto-call without turning it off (greyed out while Auto-Call is off), and **↶ Undo**.
  - **Call Settings:** Auto-Call and its timing, Read Calls Aloud and **Voice**, **Fun Facts** and **Chime on Bingo**, each a row with a switch.
  - **Game Settings:** **Win With** as six picture tiles (Line, Four Corners, X, Plus, Picture Frame, Cover All; selected ones have a red border, pick one or more), **Player Cards QR Code**, **Undo Last Call** and **New Game**.
  - **Called So Far**, then **Check a Card** (All Cards, Winners, and the card checker).
- **Voice** (next to Read Calls Aloud) opens voice settings: the voice, the speed, and the pause between the letter and the picture name. **Test Voice** plays a sample, and your choices are remembered. The list is curated for clear calling:
  - **Recommended (clear):** Google US English, Samantha, Tessa and Daniel. The first one your device has is the default.
  - **Other English voices** and **Other languages** follow.
  - **Hidden:** novelty and character voices (Sandy, Rocko, Grandma, Grandpa, Flo, Eddy, Bubbles, Zarvox…).
  - To change which voices are recommended or hidden, edit the `RECOMMENDED` and `HIDDEN` lists in `engine/caller.py`.
- **Collapsible sections:** click the chevron on **Call Settings**, **Game Settings**, **Called So Far**, **Check a Card**, **All Cards**, **Winners, in Order** or **Master Board** to collapse or expand it. Each one remembers its state.
- **Keyboard** (the **?** button and the key hints on buttons, like **Space**, **Z** and **Q**, show on laptops and desktops; they're hidden on phones and tablets): **Space** or **N** calls, **Z** undoes, **P** pauses or resumes auto-call, **Q** starts a new game (it asks first: press **Q** again or click **Clear Boards**; × or Esc cancels), **Esc** closes whatever pop-up is open (card map, bingo, QR code, Clear the Boards, shortcuts, Controls) and only exits presenter mode when nothing is open, **F** opens presenter mode, **I** opens Game Setup, and **?** lists them all.
- After each call a small see-through note, "Called **B** Bells", shows for a few seconds; in portrait it sits top right and the BINGO banner top left, and in landscape presenter mode both sit top left.
- **On phones:** the count pills sit under the title, and the top row is just Presenter and the gear. Titles always stay on one line (they shrink to fit), and phones skip the header scenes to save room. **Call Next**, ⏸ / ▶ and Undo stay pinned to the bottom of the screen, and the board switches to a compact picture-over-name layout.
- The browser tab shows the current call (e.g. "B · Bells — Christmas Picture Bingo"), and each call is announced to screen readers.
- **Read Calls Aloud** says the letter's name ("bee", not "capital B"), pauses half a second, then says the picture name as normal words.
- **Presenter** (or press **F**) opens a full-screen view for a TV or projector. **Esc** exits.
  - **The header** is a band with the theme's scene fading in from the left, the title in the middle, and the **called** and **bingos** pills under it. The **?**, **Controls** and **Exit** buttons sit on the right; Exit's icon is the presenter screen with an × in it.
  - **Start screen:** before the first call it shows a big QR code with "Scan to play on your phone", the card range and the win patterns, and the button reads **Call First Picture**. (Sets opened from a file have no player link, so it just says "Get ready…".)
  - **The call:** a giant picture in a soft circle of its letter's color, the letter badge and the name, and the fun fact under it. With Fun Facts on, the fact always gets a two-line space: a long fact shrinks to fit two lines and a short one sits centered, so the picture never changes size from call to call.
  - **Bingo moment** (optional): when a call gives a card its first bingo (and **Chime on Bingo** is on), confetti falls and a big **BINGO!** pops up with "Card #12 · Line" and that card's map with the win outlined. If several cards win on the same call, it shows the first and names the others ("tie with Card 7"). Auto-call pauses while it's up; **Back to Calling** (or ×, or Esc) closes it and resumes. It's off by default: turn it on with **Controls → Game Settings → Bingo Pop-Up** (remembered). While it's off you get the small see-through BINGO banner and the chime instead. Shortcuts wait until it's closed. Outside presenter mode you get the chime and banner instead.
  - **Dark Presenter** (in **Controls → Game Settings**, remembered) switches to a dark screen for a dim room. The card map, bingo card and keyboard-shortcut pop-ups go dark with it. The scene stays in the header under a dim wash.
  - **Controls** drops down a panel over the screen with the same two groups as the normal view, **Call Settings** and **Game Settings**, always expanded. Game Settings also has **Show Bingo Count** (the bingos pill in the header), **Bingo Pop-Up** and **Dark Presenter**. On a phone on its side, it fills the left half of the screen, top to bottom. Close the drawer with **Controls** again or with the **×** at its top right. While it's open, the header's **Exit** (× on phones) closes the drawer first instead of leaving presenter mode, and **New Game** closes it so you're straight back to calling. These are the actual controls, moved over while presenting, so both views always share one set of settings.
  - **Fun facts:** under the picture name, presenter mode shows a one-line fun fact (or, for faith pictures, a Bible reference). Each picture has five, and every **New Game** moves on to the next one, so five rounds in a row never repeat a fact. Facts are never read aloud. Turn them off with **Call Settings → Fun Facts**. They come from `facts` in the theme's `theme.json`.
  - **Call Next**, ⏸ / ▶, **↶ Undo** and the countdown sit along the bottom in portrait. In landscape they sit under the picture, so the status panel on the right gets the full height.
  - The status panel is a card with three tabs and a separate **eye** button (your choice is remembered):
    - **All Cards:** every card number, with bingos lit in red with a ★. Sized to fit the panel, with no scrollbar.
    - **Winners:** each card's first bingo, in order, with ties flagged.
    - **Called:** a mini master board. Called pictures are tinted in their letter's color with a large faint check behind them; the rest are faded. It picks whichever layout gives the biggest pictures: B‑I‑N‑G‑O across the top, B‑I‑N‑G‑O down the side (short, wide screens), or two half-boards side by side (many pictures per letter). In landscape, if the pictures would still be small, the board takes half the screen and the current picture shrinks. Tap any picture to see its letter and name.
    - **Eye:** shows or hides the panel.
    - Tap a card number (All Cards) or a winner (Winners) to pop up that card's bingo map, kept up to date as calls come in. Close it with **×**, **Esc**, or a tap outside it.
  - **Portrait or landscape:** presenter mode switches layout automatically, including when you rotate a phone or tablet mid-game. In portrait, the big call sits on top with the status panel below. In landscape, the controls sit under the picture and the status panel runs the full height on the right; on short screens like a phone on its side, everything tightens further.
  - "Last Called" shows the previous calls above the tabs (3 while a tab is showing). Presenter mode shows them instead as a column on the right of the big picture (in landscape, between the picture and the tabs panel, centered on the picture): the last 5 calls as small picture tiles tinted in their letter's color, each with its letter in the top-left corner (newest at the top), so the tabs below keep all their room. The Called tab hides it, since the board already shows every call.
- While **Auto-Call** is on, a **countdown bar** shows the seconds until the next call. It turns amber with "Auto-Call Paused" while paused.
- **Winners, in Order** (inside Check a Card) lists each card's first bingo, with the call number and how it won (Line, Four Corners, X, Plus, Picture Frame, Cover All), and flags **ties** on the same call. Click an entry to check that card. It's worked out from the call order, so it stays correct after an Undo or a change of win conditions.
- **Chime on Bingo:** when a call gives a card a new bingo, a short chime plays and a banner shows "BINGO! Card 12 — Line" (the bingo moment in presenter mode). You can turn this off.
- **Theme** and **Version** live in **⚙ Game Setup**. In the library caller they're dropdowns; a set's own `caller.html` just names its set. The **Source** line (under About these games) links to this repo and shows when the built-in library was last updated.
- **⚙ Game Setup** (top right; just the gear on phones) opens a panel, so the calling screen stays clean. It opens by itself the first time you use the app. **Theme** and **Version** pick the set that matches your printed cards; each set keeps its own calls. On the online caller, **Use as an App** has the Install App button and the iPhone/iPad steps. **Print This Set** has buttons for the selected version's **Bingo Cards (PDF)** and **Caller Sheets (PDF)**, plus a link to its folder on GitHub. On GitHub Pages or in a downloaded copy of the repo, the buttons open the files next to the page. Anywhere else, they open the files on GitHub.
- **Master Board:** called pictures are tinted in their letter's color with a large faint check behind them, and the latest call has a border in its color. **Click any picture** to mark or unmark it by hand.
- **New Game** needs two taps, so it isn't cleared by accident (in presenter mode you stay in presenter mode): the first turns it into a red **Clear Boards?** (same size, so nothing moves), and a second tap within 3 seconds clears.
- **Pause button colors:** yellow while paused. With a mouse, hovering shows what a click will do: red to pause, green to resume.
- **Screen stays awake** while presenting or auto-calling, where the browser supports it (Chrome, Edge, Safari 16.4+). Browsers pause a page when the screen goes dark, so this is what keeps auto-call going. If the screen does go dark, presenter mode stays open; tap once to get full screen back.
- **Check a Card:** first choose the win conditions under **Game Settings → Win With**: **Line** (any row, column or diagonal; on by default), **Four Corners**, **X** (both diagonals), **Plus** (middle row and column), **Picture Frame** (the outside edge) and/or **Cover All** (every square). Pick several to let any of them win. Then type the number printed on the card (e.g. Card #7) and press **Check Card**. It shows that card with its marks (faint checks), outlines the winning squares, and names each condition met. FREE counts as marked, and your choices are remembered. Close the card with its **×**, or tap the same card number again. For a winning card, **Show on Presenter** opens presenter mode with that card's map up, so the room can see it.
- **All Cards grid:** every card number in the set. After each call, cards with a bingo (under the chosen conditions) turn red with a ★, and new winners pulse briefly. A count shows how many cards are winning. Click any number to check that card.
- The game survives a page refresh in the same browser.
- **Optional:** turn on **GitHub Pages** (repo Settings → Pages → Deploy from branch `main`). The library caller is then at `https://bh-automates.github.io/BingoGenerator/`, and each set's own caller at `.../library/<theme>/generations/<set>/caller.html`. This only works if the repo is public or your plan allows Pages for private repos.

## Player cards (digital)

Players can play on their own phones instead of (or alongside) paper cards.

- **Caller:** open **⚙ Game Setup → Player Cards**. Players scan the QR code, or you send them the link (**Copy Link**, or **Share** on phones). **Show Big** fills the screen with the QR code; in presenter mode, the start screen shows it big before the first call, and **Controls → Player Cards QR Code** brings it back any time, so the room can scan it from the TV.
- **Player:** the link opens just their card, with no caller controls. They pick their card number (the number on a printed card, or one the caller hands out) or tap **Random Card**. Card #7 on a phone is exactly printed card #7: same pictures, same squares, same header scene and colors, in the set's art style.
- They tap pictures as you call them (tap again to unmark); marked squares get their letter's tint and a large faint check. When the marks make a bingo under your **Win With** choices (sent in the link), the phone shows **BINGO! Show card #7 to the caller** and buzzes. You confirm it with **Check a Card** as usual.
- Marks are saved on the player's phone, so a refresh doesn't lose them. **Clear Marks** (two taps) starts a new game. The screen stays awake while the card is open.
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
