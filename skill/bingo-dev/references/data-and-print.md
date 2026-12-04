# Printed cards, saved data, offline, code rules and content

Read this before touching the planner, seeds, `game_data()`, `pages.py`, saved browser data,
`sw.js`, QR codes, or kid-facing text such as fun facts.

## Printed cards and saved sets

- Printed cards must never change: `tests/check_library.py` (run first by the checks, before any
  rebuild) compares rebuilt cards to each committed `game.json`, and `generate.py index` refuses to
  write a set whose rebuilt cards differ. New fields in `game_data()` are fine (sets rebuild from
  settings.json); changing the planner, seeds or card order is not.
- Player cards must match printed cards square for square (the `player` test checks this).
- Pictures are stored per theme **and art style** (`themes[slug].art[artKey(g)]`: the finish, plus
  the drawing style for themes drawn several ways, whose pictures share names); use `themeArt(g)`.
  `art_key()` in `caller.py` and `artKey()` in the page must stay the same.
- Print layouts live in `engine/pages.py` (HTML in inches, printed by headless Chrome in `pdf.py`).
  Any change there changes printed output: that's on the Ask-first list.

## Saved browser data

- Old saved data must keep working: `store.get(key, default)` and tolerate missing fields.
- `localStorage` keys start with `bingo-caller:` or `bingo-player:`; always go through `store`.
- Games and player marks carry `at` (last save). Older than `STALE_MS` (6 h), or with no `at`, they
  are from an earlier party: the caller starts fresh with Restore (`freshIfOld`), player marks
  clear. Keep `at` in anything that saves progress.

## Code

- Python must run on 3.9+: no nested same-quote f-strings (3.12-only) or other new syntax. The
  fast check parses every Python file as 3.9 and flags nested same-quote f-strings; it can't see
  `int | None` annotations (3.10+), so don't use them.
- The page must work offline from a single file: no new network dependencies beyond Google Fonts.
- `sw.js` (made by `generate.py`'s `SERVICE_WORKER`) must fetch pages with `cache: 'no-cache'`:
  GitHub Pages serves everything with `max-age=600`, so otherwise a refresh shows the old version
  for 10 minutes after a merge. Keep the offline and slow-network fallback; `tests/sw_check.js`
  covers it. Tell the owner the new **app version** (Game Setup → Source) so they can confirm a
  refresh got it.
- QR codes: verify by decoding (the `qr` check uses three decoders; any one must read every code).

## Generated files

`index.html`, every `caller.html`, `library/index.json`, `library/*/svg/`, `sw.js`,
`manifest.webmanifest` and `skill/*.zip` are made by `python3 generate.py index` (the checks run it).
Never hand-edit them, and leave them out of branch commits: CI rebuilds and commits them after a
merge to main. A new saved set's own `settings.json`, `game.json` and PDFs are source and are
committed.

## Content

- Fun facts and other kid-facing text must be true. Hedge legends ("legend says", "is said to"),
  quote Bible verses only from the KJV (public domain) with references, keep facts under ~90
  characters, and leave a fact out rather than guess. Point out any that rest on commonly repeated
  but uncertain claims.
