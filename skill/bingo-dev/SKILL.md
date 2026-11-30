---
name: bingo-dev
description: Develop, fix or review the BingoGenerator caller app and engine (bh-automates/BingoGenerator) with its tests, layout checks and hard-won rules. Use for any code change to the repo; use picture-bingo-generator instead to make a new bingo set.
---

# Developing BingoGenerator

The repo makes printable picture-bingo sets and a caller web app (one self-contained HTML page with
one caller screen for every device with a Full Screen button, card checking and player cards on phones). This skill is the working routine for
changing it safely. Follow every step; most bugs in this project came from skipping one.

The repo keeps the latest copy of this skill at `skill/bingo-dev/SKILL.md`. If a copy loaded from
elsewhere differs from it, follow the repo's copy. The repo's `CLAUDE.md` has the owner's standing
preferences; `docs/BRIEF.md` is the template the owner may brief changes with.

## Map

- `engine/caller.py` — the whole caller app: `TEMPLATE` (HTML, CSS, JS in one string), `game_data()`
  (one set's data, also written as `game.json`), `_theme_block()` (pictures per theme and art style),
  `caller_html()`. Most app changes happen here.
- `engine/qr.js` — offline QR generator, embedded into the page. `engine/pages.py` — the PDF layouts.
  `engine/planner.py` — column plan and cards. `engine/svgkit.py`, `engine/theme.py` — drawing.
- `library/<theme>/` — `theme.json` (look, text, presets, `facts`), `icons.py`, `scenes.py`,
  `generations/<set>/` (settings.json, game.json, PDFs, caller.html).
- `generate.py` — CLI. `generate.py index` rebuilds every generated file.
- `tests/check_library.py` — saved sets still rebuild to exactly the printed cards.
- `tests/run_ui.py` + `tests/ui/*.js` — browser tests in headless Chrome.
- Docs to keep current: `README.md`, `docs/WALKTHROUGH.md`, `CONTRIBUTING.md`,
  `skill/picture-bingo-generator/SKILL.md`, and this file.

**Never hand-edit generated files**: `index.html`, any `caller.html` or `game.json`, `library/index.json`,
`sw.js`, `manifest.webmanifest`, `skill/*.zip`. Change the engine, then run `python3 generate.py index`.

## Routine for every change

1. **Branch from the latest main**: `git fetch origin && git checkout -B <short-name> origin/main`.
   If the user hasn't merged an earlier branch this change depends on, branch from that branch and
   say so. Never commit to main.
2. **Read before editing.** Find every place a thing is used (`grep -n`) before renaming or moving it.
   The template is one big string: edit with exact, unique replacements and check each one applied.
3. **Make the change** in the engine or theme files.
4. **Add or update a test** in `tests/ui/` for the new behavior or the bug you fixed (see Tests).
5. **Rebuild and test**:
   ```
   python3 generate.py index
   python3 tests/check_library.py
   python3 tests/run_ui.py          # rebuilds index.html first; add test names to run a subset
   ```
   All must pass. A failing check is a finding: fix the code (or a test that is genuinely wrong,
   saying why), never loosen a check to make it pass.
6. **Look at it**: `python3 tests/run_ui.py --shots <test>` saves screenshots to `tests/ui/shots/`.
   For any visual change, view at least phone portrait (390x844), phone landscape (844x390) and a
   laptop (1600x900), and each tab (Master, Called, Cards, Winners), in light and Dark Mode.
   Read the screenshots; don't assume.
7. **Check before showing** (see below): review your own screenshots against the Design principles
   and fix what fails. For larger changes, run the bingo-reviewer and fix its findings first.
8. **Update the docs** that describe what changed (README user-facing text, WALKTHROUGH internals,
   CONTRIBUTING / the set-making skill if theme authors are affected). Rebuild so the skill zip updates.
9. **Commit** with a short subject and a body listing user-visible changes and a **Calls I made**
   list. **Push the branch** and give the user the compare link:
   `https://github.com/bh-automates/BingoGenerator/compare/main...<branch>?expand=1`.
10. **Report** in plain language: what changed for the caller and players, what you fixed along the
   way, **Calls I made** (one line each, so the user can veto in one pass), which checks ran, and
   what only a real device can confirm (see Limits). Send screenshots of visual changes: only the
   sizes and modes that changed, combined into one side-by-side image when there are several.

## Making your own calls

The owner wants fewer rounds. Make reasonable decisions yourself and list them, rather than asking
about each one or shipping one tweak at a time.

**Decide and note** (don't ask): spacing, sizes, colors from the existing tokens, copy wording,
which free key to bind and where it goes in the ? list, edge-case behavior, how a new setting
behaves while Game Setup is open, test design and doc wording. Put each under "Calls I made".

**Ask first** (all questions in one go, before building): removing or renaming something the
caller can see; changing the layout structure (the three screen-shape layouts, the tab order, what
sits in the top bar); anything players see on their phones or on printed cards; new dependencies;
changes to saved data that old data might not survive. For a big redesign, mock up 2–3 options
side by side on one design canvas and ask then.

**When goals conflict**, rank them in this order:
1. It works at a real party: a phone in one hand, kids around, maybe offline.
2. It's readable from across the room on a TV.
3. Nothing moves or jumps.
4. It looks premium and consistent with what exists.
5. It takes fewer taps.
If it's still a tie, pick the option closest to what already exists.

**Briefs and batches.** The owner may send a brief in the `docs/BRIEF.md` format. Fill any missing
field from this skill. With no Checkpoint given, build directly unless something on the Ask-first
list applies. Do a whole batch on one branch with one test-and-screenshot pass at the end, not one
push per item. If items are large and unrelated, say how you split them. When asked for options,
show them side by side in one canvas or one image, not one after another.

## Design principles

These came from many rounds of revisions. Apply them to new features without being told.

- **Stability:** nothing shifts when content changes. Long text shrinks to fit on one line rather
  than wrapping. Fixed slots keep their space when empty (dashed placeholders). Fixed-height areas,
  like the fun fact's two lines, never grow and push things down.
- **Every on/off setting gets the full set:** a switch row in the right Controls section, a key in
  the right ? group, the short on-screen note ("Dark Mode On"), a saved setting through `store`,
  and a decided behavior while Game Setup is open.
- **Menus and pop-ups:** while one is open, anything that calls or changes the game (Space, N, Z, X,
  A, Q, tab keys) waits, but view and settings keys still work. Every pop-up joins the `moveIn`,
  Esc and full-screen lists, and has a Dark Mode look.
- **Menus share behavior, not placement.** Each opens where its content fits: Controls drops
  down under its button (quick settings you glance back from), Game Setup covers the screen (a
  whole setup page, opened from the gear under Controls' close button or the last button in Game Settings), the ? list sits centered
  (a reference card). What must match is behavior: a key opens and closes it, Esc closes it,
  closing Controls or Game Setup puts focus on the Controls button, and
  **Space still calls** afterwards. No dropdown arrows on top-bar buttons.
- **Line things up with what's already there:** a control that floats on its own (the eye with the
  panel hidden) aligns to the nearest existing edge (the last top-bar button's right edge), and text
  in a bar shares the buttons' centre line. Measure it in a test, don't eyeball it.
- **Hidden collapses by default.** Unless the owner says otherwise, hiding something gives its space
  back (the layout re-centres) and leaves only the control that brings it back, never an empty box.
  The other states are deliberate choices the owner asks for, each with its own space rule:
  - *collapsed / hidden*: gone, space given back (the eye hiding the tabs panel);
  - *invisible / placeholder*: not shown but its space is kept, so nothing jumps (the dashed empty
    recent-call slots, the fixed two-line fun-fact box);
  - *off / disabled*: still shown in place, dimmed and inactive (Undo before the first call).
  If a request doesn't say which, collapse. If collapsing would make things jump during play
  (see Stability), say so and ask which state is wanted rather than picking silently.
- **A lean top bar:** only ⌨, Controls and Full Screen. Anything new goes inside Controls
  (a setting row, or a full-width button at the bottom like Game Setup), not into the top bar.
- **Dark Mode covers every surface,** new ones included. Check it in the screenshots.
- **Controls:** the frame (`#sDrawer`) holds the close button and the Game Setup gear, pinned top right
  on every screen; the settings scroll inside `#sDrawerBody`, which carries the padding.
  Controls is never shorter than those two buttons (`min-height`), even with both sections folded.
- **Open state:** the Controls button turns black while Controls is open, with a white outline in Dark Mode.
- **Destructive actions take two taps.** No key skips the confirm.
- **Never take over unasked:** no automatic full screen, interrupting pop-ups off by default, and
  nothing read aloud but the call.
- **Phones first:** nothing needs hover or a keyboard, and tap targets are comfortably finger-sized.
  Laptops and TVs get the extras (names on the board, key hints) where there's room.
- **Labels by width:** icons only on phones and screens 1100 px wide or less; icon and label above that.
- **The letter's color carries meaning:** called items use their letter's tint the same way
  everywhere (Master, Called, recent calls, player cards, card maps), with the faint check.
- **One primary button per screen.**
- **One type scale per page:** in Game Setup every panel uses panel title 17px, section header 15px
  bold ink, subheader 13px bold ink, body 13px muted (bold words in ink), folds with the arrow on
  the right. New text uses these classes (`h2`, `h3`, `.note`, `details > summary .st/.sub`), never
  its own sizes; `setup_type` checks it.

## Check before showing

The owner should see a finished round, not a first draft. Before sending screenshots or the compare
link, go through your screenshots at all three sizes, in light and Dark Mode, against the Design
principles: overlaps, wrapping, things that moved, missing dark styles, cut-off text, scrollbars.
Fix what fails and look again. For larger changes (several areas, a new pop-up, a layout change),
run the bingo-reviewer and fix its findings before reporting.

## Rules learned the hard way

**One screen and full screen**
- The caller is one screen (`#stage`, opened at start-up) for every device; there is no separate
  presenter or normal view. Full Screen is just `requestFullscreen` on `#stage`, which shows only
  `#stage`, so every pop-up and panel lives inside it: add a new one's id to the `moveIn(...)` list in
  `setStage(true)`.
- The old page markup (top bar, `main`, `.mbar`) is hidden but still holds the master board tiles,
  card grid and checker the logic runs on: hand marks go through `tiles[name].click()`.
- Esc closes the top pop-up; it never closes the caller screen. Capture-phase handlers close pop-ups
  and call `stopImmediatePropagation()` / `preventDefault()`. In full screen, Chrome and Edge hand Esc
  to the page through Keyboard Lock (`navigator.keyboard.lock(['Escape'])` on `fullscreenchange`), so
  the page closes the top pop-up first and leaves full screen itself only when none is open (the
  F-key handler checks the pop-up list). Other browsers take Esc and leave full screen:
  `closePresenterPopups()` in the `fullscreenchange` handler closes the pop-up too. A new pop-up must
  be added to all three lists (`moveIn`, `closePresenterPopups`, the full-screen Esc check).
  `fullscreen_esc` fakes full screen to test this; only a real laptop confirms Keyboard Lock.

**Layout**
- Text in a row of buttons centres by its letters: `text-box:trim-both cap alphabetic` and
  `align-items:center`, never a shared baseline with smaller text. Check it in pixels, not boxes.
- Short landscape must work down to 568 px wide (smallest phones): `header_countdown` checks the
  countdown, Call Next and the header at 568–932 px, and the laptop header at 577–1080 px tall.
- Every screen shape: portrait, landscape, and short landscape (`max-height:520px`, phones on their
  side). The tabs panel is sized by script to fit with no scrollbar (`fitCells`, the Master board's
  named grid or three picture layouts). Each layout keeps a few px spare (`m`), near ties go to
  halves, and after drawing `spills()` checks the last tile's real edge and redraws smaller or as halves
  (a grid's fixed tracks can stick out of its box without a scrollbar). `board_fit` checks this. Anything added under the current call (like fun facts) takes height from the panel:
  re-run `layout` and `board_sizes`.
- The call area (picture, name, fun fact) must fit above Call Next at every real height, including a
  phone on its side with the browser bar showing (~300–360 px page). `fitHalo()` shrinks the
  picture (and the recent-calls chips) to the room left; the name and fact boxes never shrink
  (`flex:0 0 auto`). Check with `landscape_fit`. A set without fun facts keeps no fact box.
- Real phones on their side have less room than the browser window: model the system bars. The
  owner's OnePlus 12R in Chrome (915x412) loses ~24 (status), ~56 (address bar) and ~48 for the
  3-button navigation (on the side: ~867 wide, ~835 with the camera cutout; or at the bottom: ~284
  tall). `phone_side_fit` covers these sizes.
- Short landscape (≤520 px): when the recent-call chips would be under twice their letter badge,
  `sizeRecentTall()` lets the column run from the picture's top to the bottom of the name (no longer
  centred on the picture), never wider than the room beside the picture. Its size depends only on the
  screen, never on the called name (that made chips jump between calls); the name line is kept clear of
  the column and shrinks instead. If the Master board's pictures would
  still be under 16 px with the half-width panel, it takes 60% (`wider-board`) before scrolling.
- Buttons whose label changes keep their width: stack both labels in one grid cell (see `#reset .rl`).
- `[hidden]` must win over component `display` rules; `presenter-only` uses `!important` for this reason.
- Changing text or layout for one screen shape can break another: phone portrait, phone landscape,
  laptop and TV, the Controls drawer, Game Setup, and the player card all share code.

**Look (the design system)**
- New UI uses the tokens and kinds in the "Premium UI" CSS at the end of the stylesheet: `--bg`,
  `--surface`, `--line`, `--ink`, `--muted`, `--chip`; buttons `primary` (one per screen), default,
  `warn`, icon. On/off settings are `input.switch` rows (`.srow`). Labels are Title Case.
- The caller screen has its own tokens (`--sface`, `--sline`, `--sink`, `--smuted`, `--schip`) so
  `.stage.dark` works; use them inside `#stage`, never hard-coded white or black.
- Called squares everywhere use the faint check (letter tint + `--ck` mask at .22), not badges.
- Key hints (`.kh`) and `#hint` are hidden on touch and at ≤600px.

**Touch, keyboard and sound**
- Nothing may depend on hover. Hover styles go inside `@media (hover:hover)` (tapped items otherwise
  stay "hovered" on phones). Keyboard-only help (`?`) is hidden on touch devices.
- Keyboard shortcuts ignore typing in fields and modifier keys, do nothing while a confirm pop-up is
  open, and never run in player mode.
- Read-aloud says only the letter's name and the picture name. Fun facts are never spoken.
- Voices load late and piecemeal on phones (iPhones often fire no `voiceschanged`): keep re-reading
  `getVoices()` (poll, first tap, opening Voice), never let a refill shrink the list, and speak with a
  voice from a fresh `getVoices()` list, or the browser quietly uses the last voice. Device Default
  (the device's own voice) stays first and the default, so the game works if no voice loads. It means
  an English voice in the device's own English (`deviceVoice()`): Android's Chrome marks the first
  voice in its list, any language, as `default`, so never trust that flag alone.
  Streamed voices (`localService === false`, Chrome's "Google …") can silently fall back to the
  device voice and no check can detect it: keep them last and labelled, never the default. The `voices` test
  fakes `getVoices`, `speak` and `SpeechSynthesisUtterance` and first clears the list with
  `__dbg.resetVoices()`: headful Chrome on a Mac or PC has real voices, CI has none, and a test must
  pass on both. Only real phones confirm the list.
- Key repeat: calling keys ignore `e.repeat`, so a held Space calls once.
- Two-step confirms (New Game, Clear Marks) instead of `confirm()`, which some viewers block.
- Long-press gestures (hold Undo for New Game, hold Call Next for Auto-Call): CSS alone (`touch-action:none`, no user-select,
  no `contextmenu`) is **not enough on phones**: they start a text selection and cancel the
  pointer. Take the touch with a non-passive `touchstart` + `preventDefault()`, do the short-tap
  action on `touchend` (also prevented, so no ghost tap lands on whatever opened), cancel on
  sliding off, and ignore `pointerType === 'touch'` pointer events. Show a fill visible around a
  thumb plus a short note. Test with dispatched `TouchEvent`s and `PointerEvent`s; only a real
  phone confirms the feel.

**Data and printed cards**
- Printed cards must never change: `tests/check_library.py` compares rebuilt cards to each saved
  `game.json`. New fields in `game_data()` are fine (sets rebuild from settings.json); changing the
  planner, seeds or card order is not.
- Pictures are stored per theme **and art style** (`themes[slug].art[artKey(g)]`: the finish, plus
  the drawing style for themes drawn several ways, whose pictures share names); use `themeArt(g)`.
  `art_key()` in `caller.py` and `artKey()` in the page must stay the same.
- Player cards must match printed cards square for square (the `player` test checks this).
- Old saved data must keep working: `store.get(key, default)` and tolerate missing fields.
- `localStorage` keys start with `bingo-caller:` or `bingo-player:`; always go through `store`.

**Code**
- Python must run on 3.9+: no nested same-quote f-strings (3.12-only) or other new syntax.
- The page must work offline from a single file: no new network dependencies beyond Google Fonts.
- `sw.js` (made by `generate.py`'s `SERVICE_WORKER`) must fetch pages with `cache: 'no-cache'`:
  GitHub Pages serves everything with `max-age=600`, so otherwise a refresh shows the old version for
  10 minutes after a merge. Keep the offline and slow-network fallback; `tests/sw_check.js` covers it.
  Tell the owner the new **app version** (Game Setup → Source) so they can confirm a refresh got it.
- QR codes: verify by decoding (the `qr` test uses three decoders; any one must read every code).

**Content**
- Fun facts and other kid-facing text must be true. Hedge legends ("legend says", "is said to"),
  quote Bible verses only from the KJV (public domain) with references, keep facts under ~90 characters,
  and leave a fact out rather than guess. Point out any that rest on commonly repeated but uncertain claims.

## Tests

`tests/ui/<name>.js` defines `async function test(t)` and checks with `t.ok(name, condition, detail)`.
Header lines (first comment block): `// sizes: 390x844 1600x900`, `// query: ?play=...`, `// budget: 9000`.
Helpers from `tests/ui/harness.js`: `$`, `wait`, `key`, `setup()`, `present()`, `tiles()`,
`callFirst(n)`, `callNames([...])`, `count()`, `visible`, `inView`, `overlaps([...ids])`, `fits(el)`.
`window.__dbg.G` / `.T` give the loaded game and pictures; `window.__dbg.rss()` redraws the presenter panel.
Each run uses a fresh browser profile. Write the check so it would have failed before your fix.
**The page a test sees is ~143 px shorter than its `sizes` window** (headless `--dump-dom` keeps
browser chrome), while `--shots` screenshots are the full size. So `844x390` tests a 844x247 page.
To test a real height H, list `WxH+143` (e.g. `844x463` for a 320 px page); check `innerHeight` in
the detail. Make calls with `$('sNext').click()` when the call area matters: `callFirst()` only
marks tiles by hand and leaves the start screen showing.
Screenshots (`--shots`) come from a second run of the same test in the same profile, so saved
state (calls, settings) can be doubled in the picture; CSS transitions may not finish under headless
virtual time (a button can look un-toggled); and a page scrolled by the test can render blank. To
photograph something low on the page, hide the sections above it in the test instead of scrolling.

## Independent review

For larger changes, have a separate agent review the branch without seeing how it was written: in
Claude Code, the repo's `.claude/agents/bingo-reviewer.md` does this (runs the tests, reads the diff
against these rules and the Design principles, reports findings, edits nothing).

## Limits — say these, don't hide them

Headless Chrome cannot enter real full screen, keep a screen awake, play speech, show hover on touch,
or scan a QR code with a camera. After changes in those areas, ask the user to try it on a real phone,
laptop and TV, and list exactly what to try.
