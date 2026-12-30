# Design principles and the look

Read this before any visual change: a new control, setting, pop-up, layout or style.
These came from many rounds of revisions. Apply them to new features without being told.

## Principles

- **Stability:** nothing shifts when content changes. Long text shrinks to fit on one line rather
  than wrapping. Fixed slots keep their space when empty (dashed placeholders). Fixed-height areas,
  like the fun fact's two lines, never grow and push things down.
- **Every on/off setting gets the full set:** a switch row in the right Controls section, a key in
  the right ? group, the short on-screen note ("Dark Mode On"), a saved setting through `store`,
  and a decided behavior while Game Setup is open.
- **Menus and pop-ups:** while one is open, anything that calls or changes the game (Space, N, Z, X,
  A, Q, tab keys) waits, but view and settings keys still work. Every pop-up sits inside `#stage`,
  joins the Esc and full-screen lists (see caller-screen.md), and has a Dark Mode look.
- **Menus share behavior, not placement.** Each opens where its content fits: Controls drops
  down under its button (quick settings you glance back from), Game Setup covers the screen (a
  whole setup page, opened from the gear under Controls' close button or the last button in Game
  Settings), the ? list sits centered (a reference card). What must match is behavior: a key opens
  and closes it, Esc closes it, closing Controls or Game Setup puts focus on the Controls button,
  and **Space still calls** afterwards. No dropdown arrows on top-bar buttons.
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
- **Controls:** the frame (`#sDrawer`) holds the close button and the Game Setup gear, pinned top
  right on every screen; the settings scroll inside `#sDrawerBody`, which carries the padding.
  Controls is never shorter than those two buttons (`min-height`), even with both sections folded.
- **Open state:** the Controls button turns black while Controls is open, with a white outline in
  Dark Mode.
- **Destructive actions take two taps.** No key skips the confirm.
- **Never take over unasked:** no automatic full screen, interrupting pop-ups off by default, and
  nothing read aloud but the call.
- **Phones first:** nothing needs hover or a keyboard, and tap targets are comfortably finger-sized:
  44px for the tabs, the eye and the top buttons on an upright phone. On its side the tabs row is
  36px, the most it can take before the 75-ball board's layout flips (`board_fit`).
- **The bingo banner never covers the picture just called.** On phones it shows inside the top
  bar for its six seconds (solid, over the title and pills, short of the buttons); on bigger
  screens it stays see-through under the bar, beside the picture.
  Laptops and TVs get the extras (names on the board, key hints) where there's room.
- **Labels by width:** icons only on phones and screens 1100 px wide or less; icon and label above.
- **The letter's color carries meaning:** called items use their letter's tint the same way
  everywhere (Master, Called, recent calls, card maps), with the faint check. On the Master board
  the owner also asked for a ring in the letter's colour on every called square and uncalled
  pictures at 50% with their colour kept, one rule for phone and laptop, light and Dark, so called
  squares stand out without making uncalled ones hard to tell apart (`board_look` checks it); the
  latest call's ring is thicker on the board with names. In Dark Mode only called pictures get the
  pale sticker edge: an edge on every picture made called squares harder to spot. Player cards are the
  exception the owner asked for: a marked square there gets a strong tint (42%), a 3px border in
  the letter's color and the check at .4, so it reads at a glance on a phone.
- **A picked Win With pattern is green in every theme** (green border and pattern on light green;
  brighter green on deep green in Dark Mode), never the theme's colour, so "on" always reads the same.
  `controls_side` checks it.
- **One primary button per screen.**
- **One type scale per page:** in Game Setup every panel uses panel title 17px, section header 15px
  bold ink, subheader 13px bold ink, body 13px muted (bold words in ink), folds with the arrow on
  the right. New text uses these classes (`h2`, `h3`, `.note`, `details > summary .st/.sub`), never
  its own sizes; `setup_type` checks it.

## The design system

- New UI uses the tokens and kinds in the "Premium UI" CSS at the end of the stylesheet: `--bg`,
  `--surface`, `--line`, `--ink`, `--muted`, `--chip`; buttons `primary` (one per screen), default,
  `warn`, icon. On/off settings are `input.switch` rows (`.srow`). Labels are Title Case.
- A theme's colors are chosen for print and can be too pale for text. `load()` sets readable
  versions (`deepen()`: just enough black to reach 4.5 to 1, unchanged if the color already
  reads): `--inner-deep` / `--outer-deep` for a background under white text or text on white,
  `--outer-ink` for text on a chip, `--subtitle-ink` for the subtitle. Use those, never
  `--inner` / `--outer` directly, for anything with text. `readable` checks every color scheme.
- The caller screen has its own tokens (`--sface`, `--sline`, `--sink`, `--smuted`, `--schip`) so
  `.stage.dark` works; use them inside `#stage`, never hard-coded white or black.
- Every colour is a row in the colour table, `src/styles/00-colours.css`, named by family and
  lightness (`--grey-13` is nearly black, `--grey-96` nearly white; `-a45` is 45% solid). Rules use
  the names, and the check fails a colour written in any other style file (the script and markup
  still write a few of their own). Dark surfaces still have their own
  hand-written `.stage.dark` rules; giving each job one name with a light and a Dark colour is planned.
- Called squares everywhere use the faint check (letter tint + `--ck` mask at .22), not badges.
- Key hints (`.kh`) are hidden on touch and at ≤600px.
- The stylesheet grew by appending sections (Premium UI, Phone polish, Layout fixes, One screen,
  Header polish), so many selectors are defined several times and the last matching rule wins.
  Those sections are the numbered files in `src/styles/`, joined in that order. Before changing a
  style, `grep -rn` the selector there and edit the rule that actually applies (usually the one
  in the highest-numbered file), rather than adding another override.

## Check before showing

The owner should see a finished round, not a first draft. Before sending screenshots or the compare
link, go through your screenshots against these principles: overlaps, wrapping, things that moved,
missing dark styles, cut-off text, scrollbars. Fix what fails and look again. For larger changes
(several areas, a new pop-up, a layout change), run the bingo-reviewer and fix its findings first.
