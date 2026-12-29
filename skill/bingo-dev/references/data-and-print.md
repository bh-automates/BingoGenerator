# Printed cards, saved data, offline, code rules and content

Read this before touching the planner, seeds, `game_data()`, `pages.py`, saved browser data,
`sw.js`, QR codes, or kid-facing text such as fun facts.

## Printed cards and saved sets

- Printed cards must never change. Each saved set has `cards.json`, the record of its cards as
  printed (one row per card; written by `build --save-as`, never edited, never changed or invented
  by a rebuild, and a pull request that changes one already on main fails).
  `tests/check_library.py` (run first by the checks, before any rebuild) compares rebuilt cards to
  it, and `generate.py index` refuses to write anything for a set whose rebuilt cards differ. New
  fields in `game_data()` are fine (`game.json` is a built file, made again from settings.json);
  changing the planner, seeds or card order is not.
- Sheets print in the repo's fonts (`fonts/`, one row per face in `engine/fonts.py`), built into
  the page; the fit-the-text script waits for them and `pdf.py` prints after it (the `print` check
  in `run_ui.py` covers this). A first-choice font not in the table stops the build. Never rely on
  a font being installed. A character none of the fonts has still falls back to the computer's own.
- Player cards must match printed cards square for square (the `player` test checks this).
- Pictures are stored per theme **and art style** (`themes[slug].art[artKey(g)]`: the finish, plus
  the drawing style for themes drawn several ways, whose pictures share names); use `themeArt(g)`.
  `art_key()` in `engine/caller.py` and `artKey()` in `src/4-model/theme-art.js` must stay the same.
- Print layouts live in `engine/pages.py` (HTML in inches, printed by headless Chrome in `pdf.py`).
  Any change there changes printed output: that's on the Ask-first list.

## Saved browser data

- Everything the browser remembers is a row in the page's `SAVED` table: `name: [storage key,
  default, test]`. Read and write only through `store.get(name, tail)`, `store.set(name, value,
  tail)`, `store.del(name, tail)` (`tail` = the set or theme id, for keys ending in `:`).
- Old saved data must keep working: never rename a key (they start with `bingo-caller:` or
  `bingo-player:`), keep older shapes passing the row's test, and tolerate missing fields.
- A saved value of the wrong kind reads as the row's default, so damaged data never stops the
  page. A new row gets a line in `tests/ui/saved_damaged.js`.
- Games and player marks carry `at` (last save). Older than `STALE_MS` (6 h), or with no `at`, they
  are from an earlier party: the caller starts fresh with Restore (`freshIfOld`), player marks
  clear. Keep `at` in anything that saves progress.

## Code

- Python must run on 3.9+: no nested same-quote f-strings (3.12-only) or other new syntax. The
  fast check parses every Python file as 3.9 and flags nested same-quote f-strings; it can't see
  `int | None` annotations (3.10+), so don't use them.
- The page must work offline from a single file: no new network dependencies beyond Google Fonts.
- `sw.js` (made from `engine/offline_worker.js`: edit that file, never `sw.js`) must fetch pages with `cache: 'no-cache'`:
  GitHub Pages serves everything with `max-age=600`, so otherwise a refresh shows the old version
  for 10 minutes after a merge. Keep the offline and slow-network fallback; `tests/sw_check.js`
  covers it. Tell the owner the new **app version** (Game Setup → Source) so they can confirm a
  refresh got it.
- QR codes: verify by decoding (the `qr` check uses three decoders; any one must read every code).

## Generated files

`index.html`, every `caller.html` and `game.json`, `library/index.json`, `library/*/svg/`, `sw.js`,
`manifest.webmanifest` and `skill/*.zip` are made by `python3 generate.py index` (the checks run it).
Every one but the app's PNG icons is written through `put()` in `engine/built_files.py`: only when its
content changed, and a caller page that differs only in its "library updated" date keeps the saved page. So the same source
builds the same files on any day; keep it that way (no clock, no machine-dependent bytes).
`python3 generate.py status` lists built files that no longer match the source, without writing.
Never hand-edit them, and leave them out of branch commits: CI rebuilds and commits them after a
merge to main. That now includes every `game.json`. A new saved set's own `settings.json`,
`cards.json` and PDFs are source and are committed.

## Content

- Fun facts and other kid-facing text must be true. Hedge legends ("legend says", "is said to"),
  quote Bible verses only from the KJV (public domain) with references, keep facts under ~90
  characters, and leave a fact out rather than guess. Point out any that rest on commonly repeated
  but uncertain claims.
