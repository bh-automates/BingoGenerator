# styles

The page's styles. They were written in layers: a later file adjusts the ones before it, so
the files are numbered in the order they apply and are not yet one file per part.

- Reads: the tokens in `01-base.css` (`--ink`, `--line` ...), the caller screen's own tokens in
  `08-design-presenter.css` (`--sface`, `--sink` ...) and the theme colours `load()` sets when a
  game opens (`4-model/load-game.js`). `--ck` and `--star` are filled in by `engine/caller.py`.
- Writes: nothing.
- Checked by: the layout tests (`layout`, `header`, `one_screen`, `landscape_fit` ...) and
  `readable` (contrast, light and Dark).

Colours: a style file never writes a colour. A rule uses a name from `00-colours.css`
(`var(--grey-13)`), or a job name that points at one (`var(--ink)`, `var(--sface)`).
- To change one thing's colour, point its rule at another row, or add a row and use that.
- Edit a row's value only to change that exact colour wherever the styles use it: rows are named
  by what the colour is, and unrelated rules share them (`--white` is used over 100 times).
- `tests/check.py` fails a colour written in any other style file, a row that isn't `#RRGGBB` or
  `rgba(r,g,b,a)`, the same colour in two rows, a row nothing uses, and a name nothing sets.
- The table covers the style files. The script and markup still write a few colours themselves
  (`CHIP` in `3-tables/colours.js` is a copy of `--chip`; one inline `color:#fff` in
  `markup/pop-ups.html`); moving those is a later pass.

To change a style: `grep -rn '<selector>' src/styles/`, then edit the rule that wins (usually
the last one). Lines are long: read around the hit, not the whole file.

| File | Holds |
| --- | --- |
| `00-colours.css` | The colour table: every colour, once, with a name |
| `01-base.css` | The page's job names for colours (`--ink`, `--line` ...), page basics, the old banner and bar |
| `02-game-setup-gallery.css` | Game Setup: theme gallery and set box |
| `03-buttons-and-small-parts.css` | Buttons, Pause, called badge, folds, countdown, winners log, banner |
| `04-presenter.css` | The caller screen: Controls drawer, tabs panel, screen shapes |
| `05-chips-notes-and-phone-bar.css` | Called chips, the note bar, card pop-up, keyboard list, voice settings |
| `06-player-card.css` | Player card, Player Cards section and the big QR |
| `07-design-system.css` | One look for every screen: pills, top bar, panels, switches, Win With tiles, master board |
| `08-design-presenter.css` | That look on the caller screen: the call, start screen, tabs, bottom bar, Dark |
| `09-design-player-and-setup.css` | That look on the player card and Game Setup; key hints |
| `10-phone-polish.css` | Phones: titles that shrink, Controls on a sideways phone |
| `11-layout-fixes.css` | Fun-fact box, Dark pop-ups |
| `12-recent-calls.css` | Recent calls beside the picture |
| `13-one-screen.css` | One screen for every device: Controls, Game Setup over the screen, type scale, Dark Mode |
| `14-tabs-panel-hidden.css` | The eye: tabs panel hidden |
| `15-header-polish.css` | Header: scene, title, pills, short screens, countdown |
| `16-all-called-and-restore.css` | All called (Hold for Reset) and Restore Last Game |
| `17-player-card-round-2.css` | Player card: Card Options, two cards sideways, marks |
