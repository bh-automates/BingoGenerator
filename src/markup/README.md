# markup

The page's HTML, top to bottom. `engine/caller.py` fills in the placeholders: an icon (`i:name`
inside double curly braces), `__WIN_TILES__` (the Win With tiles), and `__TITLE__` and `__HEAD__`
in `head.html`.

- Reads: nothing.
- Writes: the elements the script finds by id (`$('sNext')` ...). Before renaming an id or class,
  `grep -rn` it across `src/` and `tests/`.
- Checked by: every browser test (a missing id is a script error, which fails them all).

| File | Holds |
| --- | --- |
| `head.html` | Title, the Google Fonts link, and the line that opens the styles |
| `body-start.html` | Closes the styles, opens the page body |
| `player-card.html` | A player's card on their phone: card buttons, Card Options, Choose Your Card |
| `caller-top-bar-and-controls.html` | The caller screen opens (`#stage`): top bar, Controls (Call Settings, Game Settings) |
| `caller-call-area.html` | The Dark Mode sticker-edge filters, then the call, recent calls, tabs panel, picture tip, card pop-up, bottom bar |
| `pop-ups.html` | Notes, keyboard list, Clear the Boards?, the big QR |
| `game-setup.html` | Game Setup (three panels); closes the caller screen |
| `script-start.html` | Opens the script |
| `page-end.html` | Closes the script and the page |
