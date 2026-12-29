# 5-parts

One file per thing drawn on screen. A part reads the model and draws; some still wire their own
buttons, as written.

- Reads: the model (`G`, `T`, `called`, winners) and the tables.
- Writes: the page (HTML into the elements `markup/` defines) and sizes that make things fit.
- Checked by: the layout and fit tests (`layout`, `board_fit`, `landscape_fit`, `phone_side_fit`,
  `facts_box`, `player_layout` ...), with screenshots for visual changes.

| File | Holds |
| --- | --- |
| `header-scene.js` | The scene behind the title |
| `snack-note.js` | The short note bar ("Called B Bells") |
| `now-calling-fit.js` | Fun fact choice and everything that fits the call: `fitName`, `fitTop`, `fitFact`, `fitHalo`, `placeEye`, `placeRecent` |
| `now-calling.js` | `renderStage()`: the title, the call, recent calls; `doneBar()` |
| `tabs-panel.js` | `renderStageStatus()`: the header pills (count, bingos) and the tabs Master, Called, Cards, Winners; `fitCells()` |
| `card-pop-up-and-tip.js` | The card pop-up, the bingo moment, the picture tip |
| `bingo-chime-and-banner.js` | Chime, BINGO banner, and the Chime and Fun Facts switches |
| `card-map.js` | `cardView()`: one card's bingo map and verdict |
| `player-card.js` | The player's card: `cardHtml()`, `renderPlayer()`, `fitPlayer()` |
