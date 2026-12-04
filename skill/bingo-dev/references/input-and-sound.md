# Touch, keyboard, long-press and voices

Read this before changing a keyboard shortcut, a tap or hold gesture, or read-aloud / the Voice list.

## Keyboard

- Keyboard shortcuts ignore typing in fields and modifier keys, do nothing while a confirm pop-up
  is open, and never run in player mode. Keyboard-only help (`?`) is hidden on touch devices.
- Key repeat: calling keys ignore `e.repeat`, so a held Space calls once.
- A new key goes in the right group of the ? list (Game and Menus, Screen, Calling, Tabs), with a
  decided behavior while Game Setup is open (calling keys wait; view and settings keys work).
  `shortcuts` covers every key: add yours there.

## Touch and long-press

- Nothing may depend on hover. Hover styles go inside `@media (hover:hover)` (tapped items otherwise
  stay "hovered" on phones).
- Two-step confirms (New Game, Clear Marks) instead of `confirm()`, which some viewers block.
- Double tap (player cards: unmark): no `dblclick` (phones zoom on it); cells use
  `touch-action:manipulation` and `playerTap()` times two clicks on the same square (450 ms).
- Long-press gestures (hold Undo for New Game, hold Call Next for Auto-Call): CSS alone
  (`touch-action:none`, no user-select, no `contextmenu`) is **not enough on phones**: they start a
  text selection and cancel the pointer. Take the touch with a non-passive `touchstart` +
  `preventDefault()`, do the short-tap action on `touchend` (also prevented, so no ghost tap lands on
  whatever opened), cancel on sliding off, and ignore `pointerType === 'touch'` pointer events.
  Show a fill visible around a thumb plus a short note. Test with dispatched `TouchEvent`s and
  `PointerEvent`s (`hold_undo`, `hold_next`); only a real phone confirms the feel.

## Read-aloud and voices

- Read-aloud says only the letter's name and the picture name. Fun facts are never spoken.
- Voices load late and piecemeal on phones (iPhones often fire no `voiceschanged`): keep re-reading
  `getVoices()` (poll, first tap, opening Voice), never let a refill shrink the list, and speak with
  a voice from a fresh `getVoices()` list, or the browser quietly uses the last voice.
- Device Default (the device's own voice) stays first and the default, so the game works if no
  voice loads. It means an English voice in the device's own English (`deviceVoice()`): Android's
  Chrome marks the first voice in its list, any language, as `default`, so never trust that flag.
- Streamed voices (`localService === false`, Chrome's "Google …") can silently fall back to the
  device voice and no check can detect it: keep them last and labelled, never the default.
- The `voices` test fakes `getVoices`, `speak` and `SpeechSynthesisUtterance` and first clears the
  list with `__dbg.resetVoices()`: headful Chrome on a Mac or PC has real voices, CI has none, and a
  test must pass on both. Only real phones confirm the list.
