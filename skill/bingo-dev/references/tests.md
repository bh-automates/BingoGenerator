# Writing tests, screenshots and the snapshot

Read this before writing or fixing a browser test, taking screenshots, or doing a refactor that
must not change output.

## Browser tests

`tests/ui/<name>.js` defines `async function test(t)` and checks with `t.ok(name, condition, detail)`.
Header lines (first comment block): `// sizes: 390x701 1600x757`, `// query: ?play=...`,
`// budget: 9000` (ms of virtual page time; default 9000; default size 1300x757),
`// before: <script>` (runs before the page's own script, e.g. `delete Window.prototype.speechSynthesis`).

Helpers from `tests/ui/harness.js`: `$`, `wait`, `key`, `setup()`, `present()`, `boardNames()`,
`callFirst(n)`, `callNames([...])`, `count()`, `visible`, `inView`, `overlaps([...ids])`, `fits(el)`.
`window.__dbg.G` / `.T` give the loaded game and pictures, `.called` the calls so far,
`.toggle(name)` marks by hand, `.rss()` redraws the tabs panel, `.resetVoices()` empties the voice list,
`.setGoTo(fn)` catches page reloads (Get Latest Version) instead of leaving the page,
`.open(text, name)` opens a game.json's text the way Open Game File does, `.gameLink()` returns the
Copy Link to This Game address. To test the first visit, `// before:` can clear localStorage and fix the date
(see `first_game_month.js`). (A real `File.text()` read can
lose the race with the test browser's fast-forwarded clock, so tests that only need the result use `.open`.)
The app script is one `{ … }` block, so a test can't replace a page function by assigning `window.name`;
add a setter to the `__dbg` hook in `tests/run_ui.py` instead. The hook is put in after the script's
`let G = null, T = null,` line (the first line of `src/4-model/game-state.js`): keep that line's start as it is.

- Every test ends with two more checks. "The page ran without script errors": `run_ui.py` records
  uncaught errors and rejected promises from the page's own script, and `runTest()` reports them
  (a test that expects one clears `window.__pageErrors` after checking it). "The page asked no
  outside service for anything": the test copy gets the caller's fonts from `fonts/` (`LIVE_FACES`
  mirrors the page's Google Fonts link: change both together) and Chrome runs with every outside
  address blocked.
- `python3 tests/run_ui.py print` (part of FULL) opens a sample printed sheet and checks that it
  carries its fonts, that they loaded, and that the text was fitted after them.
- CSS fades run on real time, which the virtual clock skips: a test that reads colours right after
  a change turns transitions off first (see `readable.js`).
- Each test and size runs in a fresh browser context (clean storage). Write the check so it would
  have failed before your fix. Wait for something asynchronous (a file read) with `until(cond)`,
  not a fixed `wait()`.
- `callFirst()` / `callNames()` mark by hand and leave the start screen showing. Make calls with
  `$('sNext').click()` when the call area matters.
- **Sizes are exact page sizes** in CSS px (`tests/ui_driver.js` sets the page to that size in one
  headless Chrome, on its virtual clock, several tests at once). A phone on its side with the
  browser bar showing is about `844x320`; upright, about `390x701`. Older tests list the page heights
  they were written for (701, 247, 757: the old 143 px browser-chrome offset taken off).
- Cost is per file × size, not per `t.ok`. Add checks to an existing test of the same area rather
  than a new file, and list only the sizes the behavior depends on. Needs Node 22+ (built-in WebSocket).

## Screenshots

`python3 tests/run_ui.py --shots <test>` saves one picture per size of the test's end state to
`tests/ui/shots/`, at exactly the page size, after animations finish. A page scrolled by the test
can render blank: to photograph something low on the page, hide the sections above it instead.

Pictures come at the sizes the test lists. Most tests list the page sizes they were written for
(390x701, 844x247, 1600x757); `panel_hidden` lists 390x844, 844x390 and 1600x900, and `header`
the last two. Look only at what the change touches: the sizes and modes (light, Dark) where it shows. For
every tab and pop-up at exactly 390x844, 844x390 and 1600x900, `tests/snapshot.py capture DIR` saves
the caller in 15 states (see below): open just the files you need.

## The snapshot (output must not change)

For refactors, cleanups and anything meant to leave output alone:

```
git worktree add /tmp/before origin/main      # main as it is, beside your branch
cp tests/snapshot.py tests/snapshot_screens.js tests/chrome_start.js /tmp/before/tests/   # only if the branch changed them and they still run on main; otherwise use main's own
(cd /tmp/before && python3 tests/snapshot.py capture /tmp/snap/before)
python3 tests/snapshot.py capture /tmp/snap/after
python3 tests/snapshot.py compare /tmp/snap/before /tmp/snap/after
git worktree remove --force /tmp/before
```

It renders every saved set's card sheets and caller's sheets (HTML and the printed PDF as
pictures) and the caller app (library page, one per-set page, a player card) in fixed states with
seeded calls, then compares pixel for pixel; changed pictures get a red overlay in `after/_diff/`.
The app version in Game Setup is blanked, since it changes with every code change. About 2 minutes.
The build date beside it ("library updated") is not blanked, and a page whose version changed is
stamped with today's date by this computer's clock: if the only differences are that line on the
setup pictures, capture again with main's date (GitHub stamps in UTC: `TZ=UTC python3 tests/snapshot.py capture ...`
after `git checkout -- index.html 'library/*/generations/*/caller.html'`).

A move with no rewrite (files moved between or within `src/` folders) can be held to more: build
main and the branch (`python3 generate.py index`) and compare `index.html` and every `caller.html`
byte for byte; only the app version in the Source line (and the build date beside it) may differ.

## Independent review

For larger changes, have a separate agent review the branch without seeing how it was written: in
Claude Code, `.claude/agents/bingo-reviewer.md` runs the full check, reads the diff against the
rules and Design principles, and reports findings without editing anything.
