# Writing tests, screenshots and the snapshot

Read this before writing or fixing a browser test, taking screenshots, or doing a refactor that
must not change output.

## Browser tests

`tests/ui/<name>.js` defines `async function test(t)` and checks with `t.ok(name, condition, detail)`.
Header lines (first comment block): `// sizes: 390x844 1600x900`, `// query: ?play=...`,
`// budget: 9000` (ms of page time; default 9000; default size 1300x900).

Helpers from `tests/ui/harness.js`: `$`, `wait`, `key`, `setup()`, `present()`, `boardNames()`,
`callFirst(n)`, `callNames([...])`, `count()`, `visible`, `inView`, `overlaps([...ids])`, `fits(el)`.
`window.__dbg.G` / `.T` give the loaded game and pictures, `.called` the calls so far,
`.toggle(name)` marks by hand, `.rss()` redraws the tabs panel, `.resetVoices()` empties the voice list.

- Each run uses a fresh browser profile. Write the check so it would have failed before your fix.
- `callFirst()` / `callNames()` mark by hand and leave the start screen showing. Make calls with
  `$('sNext').click()` when the call area matters.
- **Sizes are windows, and the page is 143 px shorter** (headless `--dump-dom` keeps browser
  chrome; 143 px is how much the Chrome the tests were written on kept). So `844x390` tests an
  844x247 page; to test a real height H, list `WxH+143` (e.g. `844x463` for a 320 px page) and put
  `innerHeight` in the detail. `run_ui.py` measures the Chrome it runs and corrects for any other
  offset, so sizes mean the same page on every Chrome version.
- Cost is per file × size (one Chrome launch each), not per `t.ok`. Add checks to an existing test
  of the same area rather than a new file, and list only the sizes the behavior depends on.

## Screenshots

`python3 tests/run_ui.py --shots <test>` saves one picture per size of the test's end state to
`tests/ui/shots/`. They come from a second run of the same test in the same profile, so saved state
(calls, settings) can be doubled in the picture; CSS transitions may not finish under headless
virtual time (a button can look un-toggled); and a page scrolled by the test can render blank. To
photograph something low on the page, hide the sections above it instead of scrolling.

Look only at what the change touches: the sizes (390x844, 844x390, 1600x900) and modes (light,
Dark) where it shows. To see every tab and pop-up at once, `tests/snapshot.py capture DIR` saves
the caller in 15 states × 3 sizes (see below) — open just the files you need.

## The snapshot (output must not change)

For refactors, cleanups and anything meant to leave output alone:

```
git stash -u   # or a worktree of origin/main with the new tests/snapshot*.py copied in
python3 tests/snapshot.py capture /tmp/snap/before
git stash pop
python3 tests/snapshot.py capture /tmp/snap/after
python3 tests/snapshot.py compare /tmp/snap/before /tmp/snap/after
```

It renders every saved set's card sheets and caller's sheets (HTML and the printed PDF as
pictures) and the caller app (library page, one per-set page, a player card) in fixed states with
seeded calls, then compares pixel for pixel; changed pictures get a red overlay in `after/_diff/`.
The app version in Game Setup is blanked, since it changes with every code change. About 2 minutes.

## Independent review

For larger changes, have a separate agent review the branch without seeing how it was written: in
Claude Code, `.claude/agents/bingo-reviewer.md` runs the full check, reads the diff against the
rules and Design principles, and reports findings without editing anything.
