# styles

The page's styles. They were written in layers: a later file adjusts the ones before it, so
the files are numbered in the order they apply and are not yet one file per part.

- Reads: the tokens in `01-base.css` (`--ink`, `--line` ...), the caller screen's own tokens in
  `08-design-presenter.css` (`--sface`, `--sink` ...) and the theme colours `load()` sets when a
  game opens (`4-model/load-game.js`). `--ck` and `--star` are filled in by `engine/caller.py`.
- Writes: nothing.
- Checked by: the layout tests (`layout`, `header`, `one_screen`, `landscape_fit` ...) and
  `readable` (contrast, light and Dark).

To change a style: `grep -rn '<selector>' src/styles/`, then edit the rule that wins (usually
the last one). Lines are long: read around the hit, not the whole file.

| File | Holds |
| --- | --- |
| `01-base.css` | Colour tokens, page basics, the old banner and bar |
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
