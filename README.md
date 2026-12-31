# BingoGenerator

A themed-bingo caller with images/objects for bingo squares. Play digital, paper, or hybrid

**Play it:** https://bh-automates.github.io/BingoGenerator/


Printable **picture bingo** for any theme. One command makes:

- **Bingo cards:** 2 per letter-size sheet with a cut line. Every card is different.
- **Caller's master sheet:** every picture grouped by B‑I‑N‑G‑O, with checkboxes.
- **Calling cards:** cut apart and draw from a hat. They line up over the master sheet, are tinted by letter, and come with pre-checked boxes.
- **Caller app:** a web page that runs the game. It has random calls (button, spacebar or auto-timer), calls read aloud ("B" … pause … "Bells"), the theme's header scenes (the next one each new game), the master board with every call marked (or click to mark by hand), history, undo, and a card checker. There are two versions:
  - **`index.html`** (repo home page): the **library caller**, with every saved set built in. Pick a theme, then a saved set, or use **Open Game File…** to load any set's `game.json`.
  - **`caller.html`** inside each saved set: just that one game.

**See it in action:** [How It Works](https://bh-automates.github.io/BingoGenerator/tour.html), a one-page tour (open the link, guests scan a QR code, hold the call button, play).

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
| `--style` | a drawing style, for themes drawn several ways (Standard Bingo: `plain`, `ball`, `fireworks`, `seasons`) | the preset's |
| `--orientation` | `landscape` (tall cards, square cells, name under picture) · `portrait` (wide cards) | landscape |
| `--finish` | `color` · `pastel` · `grayscale` · `coloring` (coloring page) · `sketch` (hand-drawn wobble) | color |
| `--per-letter` | difficulty: 6–15 pictures per letter (7–8 quick, 9–12 standard, 13–15 full bingo; 15 = 75-ball) | 8 |
| `--cards` | how many cards | 30 |
| `--header / --no-header` | title on each card | on |
| `--header-picture / --no-header-picture` | light scene behind the title | on |
| `--fix-letters / --no-fix-letters` | a picture starting with B/I/N/G/O goes in that column | on |
| `--alpha / --no-alpha` | A–Z column plan, left to right, A–Z within each column (off = random) | on |
| `--labels / --no-labels` | names on cards (off = pictures only) | on |
| `--free-space / --no-free-space` | FREE center square | on |
| `--title --subtitle --free-top --free-bottom` | card text | from the theme (if unset: theme name + "Picture Bingo", and plain "FREE") |
| `--card-seed` | change to get a new set of cards with the same plan | 1225 |
| `--save-as NAME` | keep this run in `library/<theme>/generations/NAME/` (refuses an existing set, whose cards may be printed; `--force` replaces it) | — |
| `--sample` | 1 sheet of cards + legend | — |

## How it's organized

```
generate.py            command line only: list / build / export / new-theme / caller / index / status
index.html             the online caller (library of every saved set) - installable app
manifest.webmanifest, sw.js, app/   install-as-app files (icon, offline support)
tour.html, tour/       How It Works page and its pictures (hand-written; linked from Game Setup)
tests/                 check.py runs the checks (fast, or `full` on every pull request); ui/ holds the browser tests
.github/workflows/     automatic checks and rebuilds
bingo.json             this repo's GitHub address (used for links in the caller app)
AGENTS.md              the map: where everything is, and where to go for each kind of change
src/                   the caller app's page, one folder per stage; the build joins the files
  order.txt            the one list of those files, in the order they are joined
  styles/              styles, numbered in the order they apply; 00-colours.css is the colour table
  markup/              the page's HTML (head, player card, caller screen, pop-ups, Game Setup)
  3-tables/            built-in data, everything the browser remembers (SAVED), colour rules, voice lists
  4-model/             the game: state and saved game, calls, wins, the player's marks
  5-parts/             one file per thing drawn on screen
  6-pages/             the caller screen, Controls, Game Setup, the player's screen
  7-shell/             saved-settings store, timers, taps and keys, read-aloud, start-up
engine/                generic - knows nothing about any theme
  caller.py            what the build fills into the caller page: the game data, the win
                       patterns table, the icons
  source.py            joins src/ in order.txt's order, exactly as written
  qr.js                QR codes for the player links
  svgkit.py            shared drawing helpers, outline wrapper, finishes
  theme.py             loads a theme pack from library/
  planner.py           B-I-N-G-O column plan + unique random cards
  pages.py             HTML/CSS layouts (landscape, portrait, legend)
  pdf.py               headless Chrome -> PDF
  fonts.py             the fonts table: one row per face in fonts/
  build_set.py         makes a set: settings -> plan and cards -> sheets, game.json, caller.html
  card_record.py       cards.json, the record of a saved set's printed cards
  library_index.py     `index`: library/index.json, the svg files, every set's built files, index.html
  app_files.py         install-as-app files: icons, manifest, and sw.js from offline_worker.js
  offline_worker.js    the offline worker's script
  built_files.py       the one way a built file is written (and what `status` compares)
  version.py           the app version and the Source line
  skill_zip.py, export_zip.py, new_theme.py   the skill zip, `export`, `new-theme`
library/
  christmas/           a theme pack
    theme.json         name, text, colors, drawing-style notes, scenes, presets
    icons.py           the pictures (SVG code)
    scenes.py          header landscapes
    svg/               every picture as its own .svg file (made by `index`)
    generations/       saved sets: settings.json, cards.json (the cards as printed), cards.pdf,
                       caller_legend.pdf, plus game.json and caller.html (built from the settings)
  index.json           the database: every theme's words (+ letter, svg path), presets, saved sets
  featured.json        which game a first-time visitor sees, by month
fonts/                 the fonts the printed sheets are set in, with their licences
skill/picture-bingo-generator/SKILL.md   the Claude skill that drives all this
skill/bingo-dev/SKILL.md                 the Claude skill for changing the app and engine
docs/WALKTHROUGH.md    how the code works, step by step
```

## Theme library

| Theme | Pictures | Presets | Scenes | Saved sets |
|---|---|---|---|---|
| `christmas` | 60 | `christ-centered`, `classic`, `nativity` | hills, forest, village, bethlehem, pond | `2026-11-27-christ-centered-30-cards`, `2026-11-27-classic-winter-30-cards` |
| `thanksgiving` | 40 | `main` | harvest, orchard, farm, geese | `2026-11-28-thanksgiving-30-cards` |
| `bridal-shower` | 40 | `main` (one group per column: love & promise, home together, support circle, family & roots, growing together) | garden, cottage, bunting | `2026-12-05-bridal-shower-30-cards` |
| `baby-shower` | 56 | `boy`, `girl`, `surprise` (32 shared pictures + 8 each; each preset has its own colors) | clouds, meadow, seaside, blossoms, balloons | `2026-12-05-baby-boy-30-cards`, `2026-12-05-baby-girl-30-cards`, `2026-12-05-baby-surprise-30-cards` |
| `home-maintenance` | 50 | `main` (a learning game, 10 per column: appliances & laundry, plumbing & drains, air & safety, exterior & yard, seal & protect; each caller line says how, how often and why) | porch, workbench, seasons | `2026-12-05-home-maintenance-30-cards` |
| `standard-bingo` | numbers 1–75, drawn 4 ways | `classic`, `ball`, `fireworks`, `seasons` | balls, confetti, fireworks, finale, seasons, hills | `classic` at 7, 8, 9, 10, 12 and 15 per letter; `ball`, `fireworks`, `seasons` at 15 |

**Standard Bingo** is classic 75-ball number bingo with the numbers as pictures: B 1–15, I 16–30,
N 31–45, G 46–60, O 61–75, each drawn in its column's color. Smaller games use the lowest numbers
of each column (8 per letter: B 1–8, I 16–23 …), so a number always keeps its column. The caller
reads calls as "B … seven". Build any look at any size, e.g.
`python3 generate.py build --theme standard-bingo --preset fireworks --per-letter 10 --no-labels --save-as 2026-12-05-fireworks-10`
(`--no-labels`: the number is already the picture). Its presets use **categories per column**
(below), so `--icons`, `fix_letters`, `alpha` and `column_seed` don't change the plan.

**Column plans.** By default a picture starting with B, I, N, G or O goes under that letter and the
rest fill A–Z (`--fix-letters`, `--alpha`; `--no-alpha` shuffles). A preset can instead set
**categories per column** in `theme.json`, e.g. `"categories": {"B": {"name": "Treats", "pictures": [...]}, ...}`:
each column holds only its category, smaller games use the top of each list, and the category
names print under the letters on the caller's master sheet and calling cards.

To add a theme, either ask Claude (with the skill) to make one or run `new-theme`
and draw the icons yourself. See `docs/WALKTHROUGH.md`.

## The database

- **`library/index.json`:** lists every theme with its words, which letter each word anchors (if any), the path to each picture's `.svg` file, its presets, and every saved set with its column plan and file paths. Themes drawn several ways also list their `styles` (the `svg/` files show the default drawing), and presets with categories per column list them under `categories`.
- **`cards.json`** in each saved set: the record of its printed cards, one row per card with all 25 squares (`null` = FREE). It is written when the set is saved, and no rebuild changes it (only `--save-as NAME --force` replaces a set on purpose); every rebuild is checked against it, and a pull request that changes an existing one fails.
- **`game.json`** in each saved set: the full game, built from the settings. It has the column plan, all 25 squares of every card (`null` = FREE), and the pictures and header scenes themselves (`assets`). It's self-contained: any caller page can open it with **Open Game File…**, even for a theme the page has never seen.

The index and every `game.json` are rebuilt automatically when a set is saved with `--save-as`.

## Using the caller app

**Install it as an app:** on the online caller (GitHub Pages), Chrome and Edge show an **Install App** button in **⚙ Game Setup**, or use the browser menu's **Install**. On iPhone or iPad, tap **Share → Add to Home Screen**. It then opens full-screen from its own icon and works offline. Sets and PDFs you've opened stay available without internet.

**Updates:** after a change is merged, GitHub Pages publishes it in a minute or two; then a refresh (or reopening the app) loads the new version. **⚙ Game Setup → Source** shows the **app version** (for example `app version ada1da4`), so you can see which one is running. Refreshing never loses your work: your settings (Dark Mode, voice, Auto-Call timing, win patterns, open panels) and the game in progress (the calls so far) are kept on the device and carry over to new versions. A game with no calls for 6 hours counts as over: the next time the caller opens (or comes back to an open tab), it starts a fresh game, and the start screen offers **Restore** in case you wanted the old one back. Restore stays available until the new game has 3 calls, so a stray tap on Call (then Undo) loses nothing. If you played on another tab or window since, an old tab you come back to picks up that game instead. Offline, or on very slow internet (more than 4 seconds), the last saved version opens instead. Still seeing an old version? **⚙ Game Setup → Seeing an Old Version? → Get Latest Version** drops the offline copy and reloads past the browser's cache, keeping your settings and games. Offline it only says so, so the saved copy is never lost. **Reset This Device** (two taps) also clears everything the caller saved in this browser: theme, voice, Win With, settings and games.

- Open **`index.html`** (all saved sets; pick one under ⚙ Game Setup) or a set's own **`caller.html`** in any browser. Both work offline; everything is inside the file.
- **One screen for every device.** There's no separate presenter mode: the same screen works on a phone, a laptop and a TV, and **⛶ Full Screen** just hides the browser around it (press **F**, or Esc to leave). Only the layout changes with the screen's shape:
  - **Phone, upright:** the call on top, the tabs panel below, and **Call Next**, ⏸ / ▶ and **↶ Undo** pinned to the bottom.
  - **Phone on its side, tablet, laptop, TV:** the call on the left with its buttons under it, the tabs panel on the right, full height.
- **One look everywhere:** the Inter font, Title Case labels, white cards on a warm background, one green **Call Next**, switches for on/off settings, and the same buttons, focus ring and spacing on every screen, pop-up and player card.
- **The top bar:** the theme's scene (big screens only; it moves to the next one with each **New Game**), the title, a **18 / 40 called** pill with a progress bar and a red **🏆 7 bingos** pill once anyone has won. On the right: **⌨** (keyboard shortcuts; keyboards only), **Controls** and **⛶ Full Screen** (icons only on phones and smaller screens). Titles always stay on one line. On a phone on its side the title, the pills and the buttons share one row and one centre line, and on a small phone the title shrinks to fit rather than running into the pills. On laptops and TVs the top bar grows a little if a short screen needs it, so the pills never touch its red line.
- **Which game opens:** a link with `?theme=…` opens that theme. Otherwise you get the set you last chose or played on this device. Anyone else gets this month's featured game (just opening the page doesn't count as choosing, so next month brings the next one) from `library/featured.json`: Thanksgiving in November, Christmas (Christ-Centered) in December, Standard Bingo Fireworks in January and July, Home Maintenance in April and October, and Standard Bingo Classic (75) the rest of the year. Edit that file to change the calendar; `tests/check_library.py` checks every entry names a saved theme or style.
- **Start screen:** before the first call, and again after every **New Game**, it names the game (the theme's picture and name, then the set, pictures and cards, e.g. "Girl · 40 pictures · 30 cards") with a **Change** button that opens Game Setup, then **How are you playing?** over two cards: **On phones** (the player QR code; tap it to show it big) and **On paper** (this set's **Bingo Cards** and **Caller Sheets** PDFs). Under them are the win patterns, and the button reads **Call First Picture**. All of it goes at the first call. (A set opened from a game.json file shows no QR or PDF cards, so the start screen just says "Get ready…"; a stand-alone `caller.html` has a **Game Setup** button instead of **Change**.) After an old game was set aside it also shows **Restore** (on big screens with the day and how many were called; on phones a **Restore Last Game** button in place of the Cards line).
- **The call:** a giant picture in a soft circle of its letter's color, the letter badge and the name (a long name shrinks to stay on one line), and the fun fact under it. With Fun Facts on, the fact always gets a two-line space: a long fact shrinks to fit and a short one sits centered, so the picture never changes size from call to call.
- **Recent calls:** the 4 calls before this one sit in a column beside the big picture, newest at the top: small picture tiles tinted in their letter's color, each with its letter in the corner. The 4 slots are always there (empty ones dashed), so nothing moves as the game gets going.
- **Spacebar** calls the next picture (holding it calls just once). **Hold Call Next for 3 seconds** to turn **Auto-Call** on (a small line on the button says "Hold for Auto"); it fills as you hold, calls straight away, and the line changes to "Hold to Stop". Hold it again to turn Auto-Call off. A tap is always a normal call. **Auto-Call** calls on a timer: 6 seconds by default. Tap the **Every 6s ▾** chip to pick 4, 6, 8, 10 or 15 seconds, or use the slider (3 to 15). While it's on, a **countdown bar** shows the seconds to the next call; ⏸ pauses it (the bar turns amber, "Auto-Call Paused"). On a phone on its side the bar stays beside the buttons with short words under it ("Next in 6s", "Paused"; just "6s" on the smallest phones), so it never runs into the tabs panel. The tab names (Master, Called, Cards, Winners) always show in full there too.
- **The tabs panel** (your tab is remembered). The **eye** hides the whole panel, leaving just a small eye button in the top-right corner: the picture, name and fun fact move to the center of the screen, which suits a TV the room is watching. On a phone held upright the picture also grows, and the four recent calls become a row under the fun fact. Tap the eye (or press **5**) to bring the panel back:
  - **Master:** the master board. Called pictures are tinted in their letter's color with a ring in that color and a large faint check behind them; pictures not called yet are at half strength. The latest call has a thicker ring on laptops and TVs. In Dark Mode a called picture also gets a thin pale edge so it stands out from the dark square. Where there's room (laptops, TVs) each picture shows its name and a click marks or unmarks it by hand. On phones it's pictures only, sized to fit: tap one to see its letter and name, with a **Mark** / **Unmark** button.
  - **Called:** every call so far, newest first, each with its call number.
    Each shows its letter in the corner, the picture, its name and its call number. In sets printed
    with names off (`--no-labels`, like Standard Bingo, where the number is the picture), the Called
    list, the card pop-up and the Master board show pictures without the repeated name, and each
    Called pill shows its letter inside, before the picture. The current
    call still shows the letter and name in large type.
  - **Cards:** every card number, with bingos lit in red with a ★, and a line saying how many cards have bingo. Tap a number to pop up that card's bingo map (its marks as faint checks, the win outlined, kept up to date as calls come in). Close it with **×**, **Esc**, or a tap outside it.
  - **Winners:** each card's first bingo, in order, with the call number and how it won (Line, Four Corners, X, Plus, Picture Frame, Cover All), and **ties** flagged. Tap one to see that card. It's worked out from the call order, so it stays correct after an Undo or a change of win conditions.
- **Controls** drops down **Call Settings** and **Game Settings**. Each folds up with the arrow on its right, and remembers whether it's open. The **✕** and a **⚙ Game Setup** gear under it sit in the top-right corner and stay put while the settings scroll, on every screen. **Game Setup** is also the last button in Game Settings, after Undo and New Game. On a phone on its side Controls fill the width under the header with Call Settings and Game Settings side by side.
  - **Call Settings:** Auto-Call and its timing, Read Calls Aloud and **Voice**, **Fun Facts**, **Show Bingo Count** (the bingos pill), **Chime on Bingo** and **Bingo Pop-Up**.
  - **Game Settings:** **Win With** as six picture tiles (pick one or more; on by default: Line), **Dark Mode**, **Player Cards QR Code**, **Undo Last Call**, **New Game** and **Game Setup**.
- **Voice** (next to Read Calls Aloud) opens voice settings: the voice, the speed, and the pause between the letter and the picture name. **Test Voice** plays a sample, and your choices are remembered. The list is curated for clear calling:
  - **Device Default (always works)** is at the top and is the default: an English voice on the phone or computer itself, in the device's own English (US English on a US phone), which plays every time, offline too. (Android's Chrome often marks the first voice in its list, in any language, as the default, so the caller doesn't rely on that.)
  - **Recommended (clear):** Samantha, Tessa and Daniel (and Google US English where it's on the device), when the device has them.
  - **Other English voices** and **Other languages** on the device follow.
  - **Google Streamed Voices (not always available)** come last. Chrome streams these from Google, and when that fails (offline, or a hiccup) the browser quietly plays its own voice instead, so you may hear Samantha. Pick one only if it plays when you press **Test Voice**.
  - Phones load their voices late, so the list keeps checking for a few seconds (and again when you open Voice); a line under it says how many voices are on the device and how many are streamed. A chosen voice that later disappears falls back to Device Default.
  - **Hidden:** novelty and character voices (Sandy, Rocko, Grandma, Grandpa, Flo, Eddy, Bubbles, Zarvox…).
  - To change which voices are recommended or hidden, edit the `RECOMMENDED` and `HIDDEN` lists in `src/3-tables/voices.js`.
- **Read Calls Aloud** says the letter's name ("bee", not "capital B"), pauses half a second, then says the picture name as normal words. Fun facts are never read aloud. Some apps open a downloaded `caller.html` in their own viewer, which has no speech at all (on Android, tapping the file in the Claude app does this). Then the switch is greyed out and says so: open the file in Chrome instead, or open the online caller and load the set's `game.json` with **Open game file**.
- **Fun facts:** under the picture name, a one-line fun fact (or, for faith pictures, a Bible reference). Each picture has five, and every **New Game** moves on to the next one, so five rounds in a row never repeat a fact. They come from `facts` in the theme's `theme.json`.
- **Chime on Bingo:** when a call gives a card a new bingo, a short chime plays and a banner shows "BINGO! Card 12 — Line" for six seconds: in the top bar on phones (so it never covers the picture just called), small and see-through under the top bar on tablets, laptops and TVs. You can turn this off.
- **Bingo Pop-Up** (off by default; **Controls → Call Settings**, remembered): instead of the banner, confetti falls and a big **BINGO!** pops up with "Card #12 · Line" and that card's map. If several cards win on the same call, it shows the first and names the others ("tie with Card 7"). Auto-call pauses while it's up; **Back to Calling** (or ×, or Esc) closes it and resumes. Shortcuts wait until it's closed.
- **Dark Mode** (**Controls → Game Settings**, remembered) darkens everything for a dim room or a TV: the screen, Controls, Game Setup and every pop-up. The header scene turns into a light-grey line drawing with no color.
- **⚙ Game Setup** (the gear in Controls, the button at the end of Game Settings, or **E**) opens over the screen; nothing is called behind it, so keys like Space only work on the calling screen. **Choose a game** shows every theme as a picture tile; under the chosen theme are its sets: a single line when it has one, a card per style (Boy / Girl / Surprise) when each style has one size, or a row per style with a button per picture count (35 Quick, 50 Medium, 75 Full …) for Standard Bingo. A set opened from a game.json file shows up there tagged **Opened**. **Copy Link to This Game** (under the set choices) copies a link that opens the caller on this exact set, e.g. `…/BingoGenerator/?theme=bridal-shower`, for a co-host or another screen; guests join with **Player Cards**. You can also type `?theme=christmas` or `?theme=christmas/classic` (a theme, or theme/style). Pick the set that matches your printed cards; each set keeps its own calls, and each theme reopens the set you last used in it. **Player Cards** has the QR code and link. On the online caller, **Use as an App** has the Install App button and the iPhone/iPad steps. **Print This Set** has buttons for the selected version's **Bingo Cards (PDF)** and **Caller Sheets (PDF)**, plus a link to its folder on GitHub. On GitHub Pages or in a downloaded copy of the repo, the buttons open the files next to the page. Anywhere else, they open the files on GitHub. **How It Works** (under the Source line in About These Games) opens the tour page, `tour.html`, in a new tab: open, scan, hold, and every way to play. **Share This Bingo** (under How It Works) is for someone who wants the bingo for their own party: a QR code and link to the online caller itself, with **Show Big**, **Copy Link** and, on phones, **Share**. It always points at the online caller's front page (every game), whichever copy or set you opened. A set's own `caller.html` has no gallery; it just names its set. The **Source** line (under About These Games) links to this repo and shows when the built-in library was last updated.
- **Keyboard** (the **⌨** button and the key hints, like **Space**, show with a keyboard; they're hidden on phones and tablets). In **Controls**, every setting shows its key beside its name (**Auto-Call A**, **Dark Mode D** …), and the buttons show theirs (Player Cards QR Code **R**, Undo **Z**, New Game **Q**, Game Setup **E**), so you can learn them without opening the list. Every shortcut sits under the left hand (the **?** list shows the same groups, in this order). The on/off keys show a short note on screen ("Dark Mode On") and are remembered as if you'd flipped them in Controls.
  - **Space** or **N**: call the next picture (even right after you've closed Controls or Game Setup, or clicked a tab).
  - **Game and Menus** (Q W E R, plus ? or / and Esc): **Q** New Game (it asks first: press **Q** again or click **Clear Boards**; × or Esc cancels), **W** Controls, **E** Game Setup, **R** the Player Cards QR code, big (R again or Esc closes it), **?** or **/** this list, **Esc** closes the top pop-up (card map, bingo, QR code, Clear the Boards, shortcuts, Controls, Game Setup) and, with nothing open, leaves Full Screen. In full screen on Chrome or Edge, Esc closes a pop-up first (hold Esc to leave full screen at once); Firefox and Safari leave full screen on Esc and close any pop-up with it.
  - **Screen** (A S D F): **A** Auto-Call (or hold Call Next), **S** Fun Facts, **D** Dark Mode, **F** Full Screen.
  - **Calling** (Z X C V B, plus P): **Z** undo the last call (hold it 3 seconds to clear all, like holding the Undo button), **X** pause or resume auto-call, **C** Chime on Bingo, **V** Read Calls Aloud (off also stops a call mid-sentence), **B** Show Bingo Count, **P** Bingo Pop-Up.
  - **Tabs** (1 2 3 4 5, plus ` or ~): **1** Master, **2** Called, **3** Cards, **4** Winners, **5** shows or hides the tabs panel; **`** or **~** steps through them in that order (Master → Called → Cards → Winners → hidden → Master).
  - While Game Setup is open, nothing is called or undone behind it: Space / N, Z, X, A (Auto-Call calls straight away), Q and the tab keys (with ` and ~) wait. The menu and settings keys still work there: E, W, R, ? / /, Esc, F, S, D, V, B, C and P.
- **New Game** needs two taps, so it isn't cleared by accident: the first turns it into a red **Clear Boards?** (same size, so nothing moves), and a second tap within 3 seconds clears and closes Controls, so you're straight back to calling.
  - **Shortcut on phones:** hold the **Undo** button for 3 seconds (or hold **Z** on a keyboard). It fills with red as you hold ("Hold for New Game…"), then asks **Clear the Boards?** (tap **Clear Boards** to start over, or Cancel). Let go early and it's a normal Undo. Once every picture is called, Undo grows into a green **Hold for Reset** button (a tap still undoes) and Call Next shrinks to a small white button.
- **Pause button colors:** yellow while paused. With a mouse, hovering shows what a click will do: red to pause, green to resume.
- **Screen stays awake** in Full Screen and while auto-call is running, where the browser supports it (Chrome, Edge, Safari 16.4+). Browsers pause a page when the screen goes dark, so this is what keeps auto-call going.
- The browser tab shows the current call (e.g. "B · Bells — Christmas Picture Bingo"), and each call is announced to screen readers.
- The game survives a page refresh in the same browser.
- **Optional:** turn on **GitHub Pages** (repo Settings → Pages → Deploy from branch `main`). The library caller is then at `https://bh-automates.github.io/BingoGenerator/`, and each set's own caller at `.../library/<theme>/generations/<set>/caller.html`. This only works if the repo is public or your plan allows Pages for private repos.

## Player cards (digital)

Players can play on their own phones instead of (or alongside) paper cards.

- **Caller:** open **⚙ Game Setup → Player Cards**. Players scan the QR code, or you send them the link (**Copy Link**, or **Share** on phones). **Show Big** fills the screen with the QR code; the start screen also shows it big before the first call, and **Controls → Player Cards QR Code** brings it back any time, so the room can scan it from the TV.
- **Player:** the link opens just their card, with no caller controls. They pick their card number (the number on a printed card, or one the caller hands out) or tap **Random Card**. Card #7 on a phone is exactly printed card #7: same pictures, same squares, same header scene and colors, in the set's art style. (Sideways the title and scene are drawn a little shorter, and **Card Title & Picture** can hide them, to give the squares room; the squares always match.)
- They tap pictures as you call them; marked squares get a strong tint of their letter's color, a border in that color and a large check, so they're easy to tell apart. To unmark, **double tap**: a single tap on a marked square leaves it marked (and highlights the note "Double tap again to unmark it"), so a slip of the finger can't undo a call. When the marks make a bingo under your **Win With** choices (sent in the link), the phone shows **BINGO! Show card #7 to the caller** and buzzes. You confirm it by tapping their card number in the **Cards** tab.
- **Top of the card:** just the card number, the win rule and **Options** (the sliders button). Options holds **Full Screen** (where the phone allows it; iPhone Safari doesn't), **Card Title & Picture** (turn off for bigger squares sideways; remembered), **Add a Second Card** (sideways only) or **Remove Card #12**, and **Clear Marks** (two taps; clears every card).
- **Sideways:** the card fills the height of the screen with nothing to scroll, and the card number, win rule, Options and the BINGO message sit in a narrow strip on the left. **Two cards:** turn the phone sideways, **Options → Add a Second Card**, and pick a number; both cards show side by side, each with its own marks, and BINGO says which card won. Turned upright, the two card numbers become tabs: tap the other one to see that card, or the shown one to change it. The second card is remembered.
- Marks are saved on the player's phone, so a refresh doesn't lose them. **Options → Clear Marks** (two taps) starts a new game. Marks left untouched for 6 hours clear on their own (the card number is kept), so yesterday's marks don't carry over. The screen stays awake while the card is open.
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
- **Pull requests:** `tests/check_library.py` confirms every picture draws and every saved set still rebuilds to exactly the cards that were printed. Then the caller is built and checked: the pages stay under their size limits, and every saved set in the page finds its pictures, scenes and card squares. `tests/run_ui.py` then runs about 2,100 browser checks in headless Chrome: the caller screen at many screen sizes, every pop-up and Esc case, keyboard shortcuts, win patterns, fun-fact rounds, player cards (matching printed cards square for square), readable text in light and Dark Mode in every colour scheme, damaged saved data, and QR codes. Every browser test also fails if the page's own script throws an error. A failing check blocks the merge.
- **After a merge:** the same checks run, then `generate.py index` rebuilds the library index, every caller page, the online caller, the app files and the skill zip, and commits them. New sets appear on GitHub Pages without anyone running anything. Last, `python3 generate.py status` confirms the built files match the source (run it yourself on `main` any time: it writes nothing).

If the rebuild can't push, set **Settings → Actions → General → Workflow permissions** to **Read and write**.

## Developing

Changing the app or engine? Read **`skill/bingo-dev/SKILL.md`** first: the routine (branch, change, test, look, document), the map of the code, a checklist of the rules this project learned the hard way (full screen, Esc, touch, layout, printed cards), and recipes for common changes. The long explanations are in `skill/bingo-dev/references/`.

```bash
python3 tests/check.py                # fast check after each edit (~5 s): rebuild, syntax, library, smoke browser tests
python3 tests/check.py layout facts   # the fast check plus these browser tests
python3 tests/check.py full           # everything, before you push (~1 min)
python3 tests/run_ui.py --shots layout   # screenshots of a test to tests/ui/shots/
python3 tests/snapshot.py capture DIR    # render every sheet and caller screen, to compare before/after a refactor
python3 generate.py status               # do the built files (index.html, caller.html ...) match the source? Writes nothing
```

Each check prints one line when everything passes and only the failures otherwise. The same source builds the same files on any day: a rebuilt page that differs only in its "library updated" date keeps the saved page, so that date means the day the page last changed. Generated files (`index.html`, every `caller.html`, `library/index.json`, `svg/`, `sw.js`) are rebuilt by GitHub after a merge, so branches don't commit them.

Tests live in `tests/ui/*.js` (one file per area); add one for every feature or bug fix. They need Google Chrome or Chromium and Node 22 or newer; the QR check also uses `pip install opencv-python-headless`.

**With Claude:** add `skill/bingo-dev/SKILL.md` as a skill so development follows the same routine. In Claude Code, `.claude/agents/bingo-reviewer.md` adds a reviewer that runs the tests and checks a branch against the rules with fresh eyes, without editing anything (ask: "have the bingo-reviewer review this branch"). `CLAUDE.md` holds the owner's standing preferences, [docs/BRIEF.md](docs/BRIEF.md) is a template for handing Claude a whole batch of changes at once, and [docs/PRODUCT_BRIEF.md](docs/PRODUCT_BRIEF.md) is one for starting a whole app in one go ([filled in for this caller](docs/PRODUCT_BRIEF_BINGO.md)).

## Contributing

Anyone can suggest a new theme or set with a pull request, and only the owner
can merge. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Fonts and credits

Printed sheets carry their fonts inside the page, so a set prints in the same fonts on any computer with Chrome; nothing needs installing. (A computer's own text settings can still shift letters by a hair.) The font files and their licences are in `fonts/` (see `fonts/README.md`): Archivo Black, Bitter, Fira Sans, Inter, Lora and Poppins under the SIL Open Font License, TeX Gyre Chorus under the GUST Font License, and DejaVu Sans under the Bitstream Vera and Arev licences.

The caller app loads the same families from [Google Fonts](https://fonts.google.com) when it is online, and falls back to the device's own fonts when it isn't. That is the only outside service the app uses.

## Printing tips

- Print at **Actual size** (not "Fit").
- Print cards in **landscape** when the orientation is landscape.
- Turn on **background graphics** so the calling-card tints print.
