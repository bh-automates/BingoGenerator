# Product brief: Picture Bingo caller (as it ended up)

The [product brief template](PRODUCT_BRIEF.md) filled in as if the whole caller had been briefed in one
go, with only the final choices (nothing that was tried and replaced). Use it as a worked example, or
as the starting brief for a rebuild.

## What and where

- **Purpose:** run picture bingo at family and church holiday parties: printable cards, a caller's
  master sheet and calling cards (PDFs), and a one-page offline caller app. Players can also play on
  their own phones.
- **Who runs it:** one host, the caller, on a laptop (often plugged into a TV) or on a phone.
- **Who watches and plays:** the whole room watches the TV. Kids and adults play on printed cards,
  or on their phones by scanning a QR code.
- **Context:** a noisy party, a TV across the room, the host often holding a phone in one hand, kids
  around, possibly no internet. The page must work offline from a single file.
- **Devices:** phone upright, phone on its side (with the browser bar showing, about 300–360 px
  tall), tablet, laptop, TV. iPhone can't do full screen for a web page, so hide that button there.
- **Looks:** light and Dark Mode from day one.
- **Themes:** Christmas first, then any theme (Thanksgiving and so on). Each theme brings its own
  pictures, letter colors, title colors, header scenes and 5 fun facts per picture.

## Screens and elements

### The calling screen (one screen for every device)

**Layouts, by screen shape only:**
- **Phone upright:** the call on top, the tabs panel below, the call buttons pinned to the bottom.
- **Phone on its side, tablet, laptop, TV:** the call on the left with its buttons under it, the tabs
  panel on the right (about 42% of the width; half on a phone on its side).

**Top bar:**
- **Title:** the theme's title and subtitle ("Christmas Picture Bingo") on one line; shrinks to fit.
- **Pills:** "N / 40 called" with a thin progress bar, and "N bingos" with a trophy, turning red once
  anyone has won ("No bingos yet" before).
- **Buttons, right side:** ⌨ (keyboards only), Controls, Full Screen. Icon and label on wide
  screens, icon only at 1100 px or less.
- **Header scene:** a landscape drawing behind the left of the bar, big screens only; the next
  scene each New Game.
- **Bottom edge:** a thin line in the theme's first color.

**Call area:**
- **Picture:** the current picture, big, centered in a soft circle tinted with its letter's color.
  It never changes size from call to call.
- **Name line:** the letter as a colored square badge, then the picture name. One line, shrinks to
  fit.
- **Fun fact:** a fixed two-line box under the name. Long facts shrink; short ones are centered.
  Faith pictures show a Bible reference.
- **Recent calls:** the 4 previous calls in a column beside the picture, newest at the top. Small
  tiles tinted in their letter's color, the letter in a corner badge. Always 4 slots; empty ones are
  dashed.
- **Call buttons:** Call Next (the one primary button, with a "Space" hint on keyboards), Pause /
  Resume (only while Auto-Call is on), Undo. Hold Undo for New Game. While Auto-Call runs, a
  countdown bar shows the seconds to the next call; it turns amber when paused.
- **Start screen** (before the first call): a big player QR code, "Scan to play on your phone",
  "Cards 1–30 · or use your printed card", "Win with Line", and the button reads "Call First Picture".

**Tabs panel:**
- **Tab row:** Master · Called · Cards · Winners, then an eye button. The chosen tab is remembered.
- **Master:** all 40 pictures in their columns. Called ones are tinted in their letter's color with
  a large faint check, and the latest has a border. With room: names shown, and a click marks or
  unmarks by hand. On phones: pictures only, sized to fit; a tap shows the name with Mark / Unmark.
- **Called:** every call so far, newest first, each with its call number.
- **Cards:** "N cards have bingo · tap a card to see its map", then every card number as a tile.
  Bingos are red with a ★.
- **Winners:** each card's first bingo, in order: card number, call number, pattern. Ties flagged.
- **Panel hidden (the eye):** only the eye stays, lined up under Full Screen. The call centers; on an
  upright phone the picture grows and the recent calls become a row under the fact.
- Everything fits without a scrollbar, except the Called and Winners lists, which scroll.

### Controls (drops down under its button)

- **Call Settings** (folds up):
  - **Auto-Call:** a switch, plus an "Every 6s ▾" chip (4, 6, 8, 10, 15 s) and a 3–15 s slider.
  - **Read Calls Aloud:** a switch, plus a Voice button that opens voice, speed, the pause between
    letter and name, and Test Voice.
  - **Fun Facts** and **Chime on Bingo:** switches.
- **Game Settings** (folds up):
  - **Win With:** 6 pattern tiles, each a small grid picture of the pattern: Line, Four Corners, X,
    Plus, Picture Frame, Cover All. Pick one or more; Line by default.
  - **Show Bingo Count, Bingo Pop-Up** (off by default) and **Dark Mode:** switches.
  - **Buttons:** Player Cards QR Code, Undo Last Call, New Game (two taps: it turns into a red
    "Clear Boards?").
- Each switch row has a name and a one-line grey hint under it.
- **Game Setup:** a full-width button with a gear and ›, pinned to the bottom edge.
- **Close:** an × in the corner.

### Game Setup (a full page under the top bar)

Three panels side by side (stacked on phones), and a Done button:
- **Game Setup:**
  - Theme and Version dropdowns, with a note to pick the set matching your printed cards.
  - Player Cards: a QR code with Show Big and Copy Link (and Share on phones).
  - Use as an App: install steps.
  - Print This Set: two buttons, Bingo Cards (PDF) and Caller Sheets (PDF), each with a one-line
    detail, a link to the set's folder, and a printing note.
- **Make Your Own Set:** two folds, "Easiest: Ask Claude" and "On Your Own Computer", with numbered
  steps and the terminal command in its own block.
- **About These Games:** where the games come from, How It Works (the tour), Share This Bingo (a QR
  code to the online caller for someone who wants the bingo for their own party, with Show Big and
  Copy Link, and Share on phones), Load Another Set (Open Game File…), and Tips as a short list.

### Pop-ups

- **Keyboard shortcuts** (keyboards only): a centered list in groups.
- **Clear the Boards?:** Clear Boards (red) and Cancel.
- **Big player QR code:** for the room to scan.
- **A card's bingo map:** the card's 5×5 grid with its marks as faint checks and the win outlined.
  It updates as calls come in.
- **Bingo Pop-Up** (when on): confetti, a big BINGO!, "Card #12 · Line" (and "tie with Card 7"), the
  card's map, and Back to Calling. With it off: a chime and a small see-through banner, "BINGO! Card
  12 — Line".
- **Short notes:** brief on-screen notes for keys ("Dark Mode On", "Hold for New Game…").

### A player's phone (from the QR link)

- **Card picker:** pick a card number, or Random Card.
- **The card:** a 5×5 grid under a B-I-N-G-O header in the letter colors, matching the printed card
  square for square, with FREE in the middle when the set has one. Tapping marks a square with a
  strong tint of its letter's color, a border and a check; a double tap unmarks it.
- **Win:** "BINGO! Show card #7 to the caller", using the host's Win With choices.
- **Card Options:** Full Screen, Card Title & Picture on/off, a second card (sideways, two cards
  side by side; tabs upright), and Clear Marks (two taps).
- **No caller controls.**

### Printed sheets (PDFs)

- **Bingo cards:** two per letter-size sheet: printed landscape, two tall cards side by side (or
  portrait, two wide cards stacked). A B-I-N-G-O header in the letter colors, a 5×5 grid of
  pictures with their names, FREE center ("FREE / Merry Christmas"), the card number, a two-color
  frame.
- **Caller sheets:** a master sheet of every picture by column with empty boxes to tick, plus
  cut-apart calling cards (tinted, with check boxes).

## Data and tracking

- **Domain rules:**
  - Five columns, B I N G O, each with its own color.
  - A set has 40 pictures split across the columns and about 30 cards. Each card is 5×5, drawn from
    its columns, with an optional FREE center.
  - Six win patterns; a card wins with any chosen pattern.
- **Recorded:**
  - The order of calls. Hand marks on the Master tab count as calls.
  - Which header scene is showing, and which fun-fact round.
- **Worked out from the call order:**
  - Which cards have bingo under the chosen patterns, and how many.
  - Each card's first bingo (call number and pattern), with ties.
  - This is recalculated, so Undo or changing Win With keeps it correct.
- **Remembered in this browser:**
  - **Calls, per set:** a refresh doesn't lose the game, and each set keeps its own.
  - **Settings:** the voice (and its speed and pause), Fun Facts, Chime, Show Bingo Count, Bingo Pop-Up, Dark
    Mode, Win With, the chosen tab, whether the panel is shown, which Controls sections are folded,
    and the last set opened.
  - **On a player's phone:** their marks per card, and their last card number.
- **Shared:** the player link carries the set, the Win With patterns and optionally a card number.
  Nothing syncs back: players mark their own cards, as on paper.
- **Fixed forever:** once a set is saved, its printed cards never change, and every rebuild must
  match them.

## Visual language

- **Mood:** festive but calm; premium; readable from across a room; friendly to kids without
  looking childish.
- **References:**
  - The call: a TV's "now playing" screen, with one big picture and a clear name.
  - Menus and setup: calm modern settings pages (the quiet, tidy style of Linear or Stripe).
- **Color roles:**
  - **Letter colors:** each letter has one color (Christmas: B red, I green, N gold, G blue, O plum).
    It's used everywhere that letter appears: the badge, the picture's circle, recent-call tiles,
    Master tints, card headers.
  - **Theme colors:** the title, subtitle, header line and card frames.
  - **Primary button:** Call Next, in the theme's green.
  - **Red** means bingo (pills, lit card numbers) or a destructive action (Clear Boards).
  - **Neutrals:** a warm off-white background, white panels, near-black text, grey secondary text.
- **Pictures:** flat cartoon clip-art: bold simple shapes, saturated colors, a rounded dark outline
  on everything, small white highlights. Readable at about 0.6 inch on paper.
- **Interface icons:** thin single-color outline icons on a 24-point grid (gear, sliders, eye,
  full screen, undo and so on).
- **Type:**
  - **Title:** a serif display face (Lora).
  - **Letter badges:** a heavy slab serif (Bitter).
  - **Everything else:** a clean sans (Inter).
  - The call name is big and bold. Menu and setup text is quiet: 13 px grey body, dark bold for key
    words.
- **Shapes:** rounded panels and tiles (about 16–20 px corners), pill-shaped chips, round icon
  buttons, shadows only where something floats.
- **Dark Mode:** a near-black background with dark grey panels and light text. Letter tints get
  deeper. The header scene becomes light-grey outlines with no color. QR codes stay black on white.

## Interaction model

- **Full Screen** (⛶ or F) only hides the browser around the same screen.
- **Menus share behavior:**
  - A key opens and closes each one.
  - Esc closes the top layer first, even in full screen (Chrome and Edge), and leaves full screen
    only when nothing is open.
  - Closing a menu puts focus on Controls, and Space still calls afterwards.
  - While Game Setup is open, nothing is called behind it.
- **Primary action:** Call Next (Space or N). One primary button per screen.
- **Destructive actions, each two steps:**
  - **New Game:** two taps, or Q twice, or hold Undo (or Z) for 3 seconds, then Clear Boards.
  - **Clear Marks** on a player's card: two taps.
- **Keyboard: full parity, all under the left hand.** Each on/off key shows a short note and saves
  the setting. The ? list, in this order:
  - **Space** or **N:** call the next picture.
  - **Game and Menus:** Q New Game, W Controls, E Game Setup, R big player QR code, ? or / this list,
    Esc close / leave Full Screen.
  - **Screen:** A Auto-Call, S Fun Facts, D Dark Mode, F Full Screen.
  - **Calling:** Z Undo (hold button 3s to clear all), X Pause / Resume, C Chime on Bingo, V Read
    Calls Aloud (off also stops a call mid-sentence), B Show Bingo Count, P Bingo Pop-Up.
  - **Tabs:** 1 Master, 2 Called, 3 Cards, 4 Winners, 5 show / hide the panel, ` or ~ cycle
    through 1–5.
- **Touch:**
  - Hold Undo 3 seconds for Clear the Boards?. The button fills with red and a note says "Hold for
    New Game…". A quick tap is a normal Undo, sliding off cancels, and the phone never selects text.
  - Nothing depends on hover.
- **Sound and screen:**
  - Read aloud says only the letter's name, a short pause, then the picture name. Fun facts are
    never spoken. Voices are curated: clear ones recommended, novelty voices hidden.
  - Keep the screen awake in full screen, during Auto-Call, and on player cards.
- **Content:** fun facts must be true and under about 90 characters. Hedge legends; quote Bible
  verses only from the KJV, with references.

## Principles

- **Stability:** nothing moves when content changes. Text shrinks rather than wrapping; empty slots
  keep their space.
- **Every on/off setting gets the full set:** a Controls switch, a key in the right ? group, a short
  on-screen note, a remembered setting, and a decided behavior while Game Setup is open.
- **Menus share behavior, not placement.**
- **A lean top bar:** only ⌨, Controls and Full Screen. Anything new goes inside Controls.
- **Hidden collapses by default.** Invisible (space kept) or off (shown, dimmed) only when asked.
- **Line things up with what's already there:** shared edges and center lines, measured.
- **One type scale per page.**
- **Destructive actions take two steps.**
- **Never take over unasked:** no automatic full screen, interrupting pop-ups off by default.
- **Phones first:** no hover or keyboard needed; laptops and TVs get the extras.
- **The letter's color carries meaning:** the same tint everywhere.
- **Dark Mode covers every surface.**

**When they conflict:**
1. It works at a real party: a phone in one hand, kids around, maybe offline.
2. It's readable from across the room on a TV.
3. Nothing moves or jumps.
4. It looks premium and consistent.
5. It takes fewer taps.

**States:** collapsed (space given back) / invisible (space kept) / off (shown, dimmed). Default:
collapsed.

## Process

- **Round 1:** one design canvas showing phone upright, phone on its side, laptop and TV × light and
  Dark Mode × these states: start screen, mid-game, a bingo, Controls open, Game Setup open, panel
  hidden, a player's phone. All open questions listed once.
- **Round 2:** build to the approved mock. Small calls made and listed as "Calls I made". The
  approved look is written down as a design system (tokens, button kinds, type scale).
- **Round 3:** I test on a real phone, laptop and TV against a checklist and send one numbered list
  back.
- **Working style:**
  - A branch per change from the latest main, pushed with a compare link; I merge.
  - All tests pass before pushing.
  - Screenshots at phone upright, phone on its side and laptop, light and dark.
  - Docs and the skills kept current.
  - Say what only a real device can confirm.

**Done when:**
- Every screen and state above matches the mock at every screen shape, light and dark, with nothing
  overlapping or cut off.
- The printed cards rebuild unchanged.
- Phone and laptop checks pass on real devices: long press, full-screen Esc, the sideways browser
  bar, wake lock, speech and QR scanning.
