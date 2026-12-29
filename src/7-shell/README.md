# 7-shell

What keeps the app running around the screens: saved settings, timers, taps and keys, sound,
start-up.

- Reads: the model; browser features (storage, speech, wake lock, the offline worker).
- Writes: saved settings, through `store` only.
- Checked by: `shortcuts`, `controls_keys`, `hold_next`, `hold_undo`, `voices`, `no_speech`,
  `saved_damaged`, `first_run`. Speech, wake lock and real full screen need a real device.

| File | Holds |
| --- | --- |
| `store.js` | `store.get / set / del`: the only way in or out of saved data (rows are in `3-tables/saved.js`) |
| `read-aloud.js` | Voice settings and list, `say()` |
| `auto-call.js` | Auto-Call timer, countdown, Pause, keeping the screen awake |
| `undo-and-holds.js` | Undo; hold Undo for New Game, hold Call Next for Auto-Call, hold Z |
| `keyboard.js` | Keyboard shortcuts, `flash()` notes, the keyboard list |
| `tab-taps.js` | Tab buttons, the eye, refitting when the panel changes |
| `get-latest.js` | Get Latest Version and Reset This Device |
| `share-taps.js` | QR, Copy Link and Share buttons |
| `install-app.js` | Install App and the offline worker |
| `start.js` | Start-up: player link or caller, which game opens first |
