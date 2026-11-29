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
- **Looks:** light and Dark Mode from day one. Dark Mode covers every surface.
- **Themes:** Christmas first, then any theme (Thanksgiving and so on). Each theme has its own
  colors, pictures, header scenes and 5 fun facts per picture.

## Interaction model

**One screen for every device.** No separate presenter view. Full Screen (⛶ or F) only hides the
browser around the same screen.

**Three layouts, by screen shape only:**
- **Phone upright:** the call on top, the tabs panel below, Call Next / Pause / Undo pinned to the
  bottom.
- **Phone on its side, tablet, laptop, TV:** the call on the left with its buttons under it, the tabs
  panel on the right (about 42% of the width; half the width on a phone on its side).
- On a short screen the picture shrinks so the name and fun fact always fit above Call Next.

**Always visible:**
- **Top bar:** the title on one line (shrinks to fit), an "N / 40 called" pill with a progress bar,
  and a red "N bingos" pill. On the right only **⌨** (keyboards only), **Controls** and **Full
  Screen**, icons only at 1100 px wide or less. Title and pills share the buttons' center line.
- **Header scene** (big screens only): full strength in light mode, fading out at its right edge.
  In Dark Mode it's drawn as light-grey outlines with no color.
- **The call:** a big picture in a soft circle of its letter's color, the letter badge and the name
  (one line, shrinks to fit), and a fun fact in a fixed two-line box under it (long facts shrink;
  short ones are centered). The picture never changes size from call to call.
- **Recent calls:** the 4 calls before this one, newest first, as tiles tinted in their letter's
  color with the letter in the corner. 4 fixed slots; empty ones dashed. Beside the picture,
  centered on it.
- **Start screen:** a big player QR code with "Scan to play on your phone", the card range, the win
  patterns, and a **Call First Picture** button.

**Tabs panel:** **Master · Called · Cards · Winners**, plus an eye button. The chosen tab is
remembered.
- **Master:** called pictures tinted in their letter's color with a large faint check. With room:
  names shown, and a click marks or unmarks by hand. On phones: pictures only; a tap shows the name
  with a Mark / Unmark button.
- **Called:** every call, newest first, with its call number.
- **Cards:** "N cards have bingo" and the card numbers. Tap a number for that card's bingo map.
- **Winners:** each card's first bingo, in order, with how it won and ties flagged.
- **The eye** collapses the panel completely. Only the eye stays, lined up under Full Screen (same
  size, right edges matching). The call centers on screen and the fun fact keeps its width. On an
  upright phone the picture grows and the recent calls become a row under the fact.

**Layers on top** (each opens where its content fits; all behave the same):
- **Controls** drops down under its button: **Call Settings** (Auto-Call with an "Every 6s ▾" chip
  for 4–15 s, Read Calls Aloud with Voice, Fun Facts, Chime on Bingo) and **Game Settings** (Win With
  as 6 pattern tiles: Line, Four Corners, X, Plus, Picture Frame, Cover All; Show Bingo Count; Bingo
  Pop-Up, off by default; Dark Mode; Player Cards QR Code; Undo Last Call; New Game). Both sections
  fold up with the arrow on the right and remember it. A full-width **Game Setup** button is pinned
  at the bottom. On a phone on its side, Controls fills the left half.
- **Game Setup** is a full page under the top bar: Theme and Version, Player Cards (QR, Show Big,
  Copy Link), Use as an App, Print This Set, Make Your Own Set, About These Games. One type scale:
  panel titles 17 px, section headers 15 px bold, subheaders 13 px bold, body 13 px grey. It opens
  by itself the first time.
- **The ? list** (keyboards only) sits centered.
- Also: **Clear the Boards?**, the big player QR code, a card's bingo map, and the **Bingo Pop-Up**
  (confetti, BINGO!, the card and its map, Back to Calling; auto-call pauses). With the pop-up off, a
  bingo gets a chime and a small see-through banner.
- **Shared behavior:** a key opens and closes each one. Esc closes the top layer first, even in full
  screen (Chrome and Edge), and leaves full screen only when nothing is open. Closing a menu puts
  focus on Controls, and Space still calls afterwards. While Game Setup is open, nothing is called
  behind it.

**Primary action:** **Call Next** (Space or N). One primary button per screen.

**Destructive actions, each two steps:**
- **New Game:** two taps, or Q twice, or hold Undo (or Z) for 3 seconds, then **Clear Boards**.
- **Clear Marks** on a player's card: two taps.

**Keyboard: full parity, all under the left hand.** Each on/off key shows a short note ("Dark Mode
On") and saves the setting. The ? list, in this order:
- **Space** or **N:** call the next picture.
- **Game and Menus:** Q New Game, W Controls, E Game Setup, R big player QR code, ? or / this list,
  Esc close / leave Full Screen.
- **Screen:** A Auto-Call, S Fun Facts, D Dark Mode, F Full Screen.
- **Calling:** Z Undo (hold button 3s to clear all), X Pause / Resume, C Chime on Bingo, V Read
  Calls Aloud (off also stops a call mid-sentence), B Show Bingo Count, P Bingo Pop-Up.
- **Tabs:** 1 Master, 2 Called, 3 Cards, 4 Winners, 5 show / hide the panel, ` or ~ cycle through
  1–5.

**Touch:**
- Hold **Undo** 3 seconds for Clear the Boards?. The button fills with red and a note says "Hold
  for New Game…". A quick tap is a normal Undo, sliding off cancels, and the phone never selects text.
- Nothing depends on hover.

**Sound and screen:**
- Read aloud says only the letter's name, a short pause, then the picture name. Fun facts are never
  spoken. Voices are curated: clear ones recommended, novelty voices hidden.
- Keep the screen awake in full screen, during auto-call, and on player cards.

**Players' phones:** each phone card matches its printed card square for square. Tapping marks a
square with its letter's tint and a faint check, and BINGO shows using the host's Win With choices.
Marks survive a refresh. No syncing with the caller.

**Printing:** cards and caller sheets as PDFs, printed at "Actual size", cards landscape. Printed
cards never change once a set is saved.

**Content:** fun facts must be true and under about 90 characters. Hedge legends; quote Bible verses
only from the KJV, with references.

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
  hidden. All open questions listed once.
- **Round 2:** build to the approved mock. Small calls made and listed as "Calls I made".
- **Round 3:** I test on a real phone, laptop and TV against a checklist and send one numbered list
  back.
- **Working style:**
  - A branch per change from the latest main, pushed with a compare link; I merge.
  - All tests pass before pushing.
  - Screenshots at phone upright, phone on its side and laptop, light and dark.
  - Docs and the skills kept current.
  - Say what only a real device can confirm.

**Done when:**
- Every layout and state above matches the mock at every screen shape, light and dark, with nothing
  overlapping or cut off.
- The printed cards rebuild unchanged.
- Phone and laptop checks pass on real devices: long press, full-screen Esc, the sideways browser
  bar, wake lock, speech and QR scanning.
