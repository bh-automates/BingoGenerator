# 6-pages

The screens: they arrange parts and open and close.

- Reads: the model and parts.
- Writes: which screen or panel is showing; Game Setup's lists and links.
- Checked by: `controls`, `start_setup`, `theme_gallery`, `presenter_popups`, `fullscreen_esc`,
  `first_game_*`, `player_qr`, `player`.

| File | Holds |
| --- | --- |
| `caller-screen.js` | `openStage()`, Full Screen, closing pop-ups one layer per Esc |
| `controls.js` | The Controls drawer; Bingo Pop-Up, Dark Mode and Show Bingo Count switches |
| `controls-folds.js` | Call Settings and Game Settings fold up |
| `game-setup.js` | Opening and closing Game Setup |
| `game-setup-picker.js` | Theme gallery and sets, game links (`?theme=`) |
| `game-setup-print.js` | Print This Set links |
| `game-setup-about.js` | The Source line (app version) and the How It Works link |
| `game-setup-open-file.js` | Open Game File |
| `player-link-and-qr.js` | The player link and its QR code, big and small |
| `player-screen.js` | The player's screen: Choose Your Card, Card Options, taps, `startPlayer()` |
