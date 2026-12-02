# The caller screen: structure, full screen, pop-ups and layout

Read this before changing the caller screen's structure, a pop-up or menu, Esc or full-screen
behavior, or anything that changes sizes on phones (call area, tabs panel, header, Controls).

## Structure

- The caller is one screen, `#stage`, opened at start-up by `openStage()` (the last line of the
  script; player mode never opens it) for every device. There is no separate presenter or normal
  view, and no hidden old page: the Master board, Called, Cards and Winners tabs are drawn by
  `renderStageStatus()` from the game state.
- State: `called` (call order), `G` (the game), `T` (its pictures). A call goes through `next()`;
  a hand mark through `toggleCall(name)`; both end in `render()`, which runs `updateWinners()`
  (bingo detection with `evalCard()`, the chime and the bingo moment) and `renderStage()`.
- Call Settings (`#callBody`) and Game Settings (`#gameBody`) sit in Controls (`#dCall`, `#dGame`).
- Changing text or layout for one screen shape can break another: phone portrait, phone landscape,
  laptop and TV, the Controls drawer, Game Setup and the player card all share code.

## Full screen, Esc and pop-ups

- Full Screen is `requestFullscreen` on `#stage`, which then shows only `#stage`, so every pop-up
  and panel lives inside it in the markup.
- Esc closes the top pop-up; it never closes the caller screen. Capture-phase handlers close pop-ups
  and call `stopImmediatePropagation()` / `preventDefault()`. In full screen, Chrome and Edge hand Esc
  to the page through Keyboard Lock (`navigator.keyboard.lock(['Escape'])` on `fullscreenchange`), so
  the page closes the top pop-up first and leaves full screen itself only when none is open. Other
  browsers take Esc and leave full screen: `closePresenterPopups()` in the `fullscreenchange`
  handler closes the pop-up too.
- **A new pop-up** goes inside `#stage` in the markup and joins the three id lists of open pop-ups:
  the Esc `keydown` listener (`lastPopupEsc`), `closePresenterPopups()`, and the full-screen Esc check
  in the key handler (which also lists `sTip`). It needs a Dark Mode look.
- `fullscreen_esc` fakes full screen to test this; only a real laptop confirms Keyboard Lock.
- `[hidden]` must win over component `display` rules; `presenter-only` uses `!important` for this.

## Layout rules

- Every screen shape: portrait, landscape, and short landscape (`max-height:520px`, phones on their
  side). Short landscape must work down to 568 px wide (smallest phones): `header_countdown` checks
  the countdown, Call Next and the header at 568–932 px, and the laptop header at 577–1080 px tall.
- Text in a row of buttons centres by its letters: `text-box:trim-both cap alphabetic` and
  `align-items:center`, never a shared baseline with smaller text. Check it in pixels, not boxes.
- The tabs panel is sized by script to fit with no scrollbar (`fitCells`, the Master board's named
  grid or three picture layouts). Each layout keeps a few px spare (`m`), near ties go to halves,
  and after drawing `spills()` checks the last tile's real edge and redraws smaller or as halves (a
  grid's fixed tracks can stick out of its box without a scrollbar). `board_fit` checks this.
  Anything added under the current call (like fun facts) takes height from the panel: re-run
  `layout` and `board_sizes`. If the Master board's pictures would still be under 16 px with the
  half-width panel, it takes 60% (`wider-board`) before scrolling.
- The call area (picture, name, fun fact) must fit above Call Next at every real height, including
  a phone on its side with the browser bar showing (~300–360 px page). `fitHalo()` shrinks the
  picture (and the recent-calls chips) to the room left; the name and fact boxes never shrink
  (`flex:0 0 auto`). Check with `landscape_fit`. A set without fun facts keeps no fact box.
- Real phones on their side have less room than the browser window: model the system bars. The
  owner's OnePlus 12R in Chrome (915x412) loses ~24 (status), ~56 (address bar) and ~48 for the
  3-button navigation (on the side: ~867 wide, ~835 with the camera cutout; or at the bottom: ~284
  tall). `phone_side_fit` covers these sizes.
- Short landscape (≤520 px): when the recent-call chips would be under twice their letter badge,
  `sizeRecentTall()` lets the column run from the picture's top to the bottom of the name (no longer
  centred on the picture), never wider than the room beside the picture. Its size depends only on
  the screen, never on the called name (that made chips jump between calls); the name line is kept
  clear of the column and shrinks instead.
- Buttons whose label changes keep their width: stack both labels in one grid cell (see `#reset .rl`).
