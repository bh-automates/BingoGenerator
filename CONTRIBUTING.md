# Contributing a theme or set

Thanks for adding to the Picture Bingo library! Anyone can **suggest** changes
with a pull request (PR). Only the repo owner can merge them, so nothing
changes here until it has been reviewed.

> **Just want to play your own set?** You don't need to contribute anything.
> Open the online caller at **https://bh-automates.github.io/BingoGenerator/**,
> click **⚙ Game Setup → Open Game File…** and choose your set's `game.json`.

## What makes a good contribution

- **A new theme**, e.g. Easter, Thanksgiving, Ocean Animals, or a classroom
  unit. It comes as a new folder in `library/<theme>/` with its pictures,
  header scenes and at least one saved set.
- **A new saved set** for an existing theme: a different preset, difficulty,
  card count or layout, in `library/<theme>/generations/<set-name>/`.
- **Fixes or improvements** to the engine, the caller app or the docs.

## Option A: with Claude (easiest)

1. **Fork** this repo: click **Fork** at the top right of the repo page. That
   gives you your own copy at `github.com/<you>/BingoGenerator`.
2. In Claude, connect your GitHub account, then add the Picture Bingo skill if
   you haven't yet. Download `skill/picture-bingo-generator.zip` and upload it
   under **Customize → Skills → + → Create skill → Upload a skill**.
3. Ask Claude, for example: *"Use the picture bingo generator with my fork
   `<you>/BingoGenerator` to make an Easter set, then open a pull request to
   bh-automates/BingoGenerator."*
4. Claude runs the setup interview and shows you a sample. When you approve,
   it saves the theme and set to a branch in **your fork** and gives you the
   link to open the pull request here.

## Option B: by hand

Needs Python 3.9+ and Google Chrome.

```bash
git clone https://github.com/<you>/BingoGenerator && cd BingoGenerator
git checkout -b add-easter-theme
python3 generate.py new-theme easter --name "Easter"
# draw the pictures in library/easter/icons.py, list them in library/easter/theme.json
python3 generate.py build --theme easter --sample            # check the sample
python3 generate.py build --theme easter --save-as 2026-04-01-easter-30-cards
git add -A && git commit -m "Add Easter theme" && git push -u origin add-easter-theme
```

Then open the pull request from your fork on GitHub (**Contribute → Open pull
request**). `docs/WALKTHROUGH.md` explains how icons, scenes and settings work.

## Guidelines

**Pictures**
- 100×100 canvas, simple and bold, readable at about 0.6 inch.
- Keep drawings light: every picture is built into the caller page that each guest's phone
  downloads, and the checks hold that page under a size limit. A typical theme adds about
  0.1 MB; if "page size" fails on your pull request, simplify the heaviest drawings.
- One consistent drawing style per theme, written down in `theme.json` →
  `drawing.style`. A theme may offer several complete looks of the same pictures
  (`STYLES` in `icons.py`, picked by a preset's `style`, like Standard Bingo's
  plain, ball, fireworks and seasons); each look stays consistent on its own.
- Write `look` colors as six-digit hex (`#C8102E`). Printed cards use them exactly; on screen the
  caller deepens a pale color just enough for text on it to read, so pick colors for the page.
- A preset may also carry its own `look` (frame, title and letter colors), so one set of
  pictures can print in several color schemes (Baby Shower's boy, girl and surprise presets).
- In the caller's **Game Setup**, each theme is a tile showing one of its pictures (`theme.json` →
  `thumb`, a picture name; otherwise its first picture). A theme with several presets also needs a
  short `name` and `note` on each preset (`"name": "Girl", "note": "It's a girl"`): they label
  the set's card or row there and on the start screen.
- No `stroke-dasharray` or `opacity` in pictures (they bloat the PDFs); use solid tints.
- Only the theme's own palette.
- No copyrighted characters, logos or brands.
- Make similar subjects clearly different from each other.

**Fun facts**
- Add five short, true, kid-friendly facts per picture under `facts` in
  `theme.json`, as a list (`"Reindeer": ["Both male and female reindeer grow antlers.", …]`).
  The caller shows the next one each round. Themes whose pictures aren't things
  (Standard Bingo's numbers) can leave facts out.
  Keep each under about 90 characters. Faith pictures can use a Bible
  reference. Facts show under the picture on the caller screen and are never read aloud.

**Text**
- The card title is the theme's name + "Picture Bingo".
- Don't reuse another theme's wording, e.g. "Merry Christmas".

**Scenes**
- 500×188 canvas, pale colors.
- Keep the middle third clear for the title.

**Saved sets**
- Commit `settings.json`, `cards.json` (the record of the cards you printed), `cards.pdf` and
  `caller_legend.pdf`. `game.json` and `caller.html` are rebuilt automatically after merging, so
  leave them out.
- Use the fonts in `fonts/` for a theme's look and for any words inside a picture. A new font needs
  its file and licence added there and a row in `engine/fonts.py`.
- Name the folder `YYYY-MM-DD-description-N-cards`.

**Leave other themes alone**
- Don't edit other themes' pictures or saved sets.
- Never change the seeds or column plan of an existing set: people may
  already have printed those cards. Save a new set instead.

**Keep it family-friendly.**

An automatic check runs on every pull request. It makes sure every picture
draws and every saved set still rebuilds to exactly the cards that were
printed. You can run the same checks yourself: `python3 tests/check.py` (fast) or
`python3 tests/check.py full` (everything). Changing the caller app or engine? See
`skill/bingo-dev/SKILL.md` for the development routine and `AGENTS.md` for where things are
(the caller app's page is in `src/`).
After merging, GitHub rebuilds `library/index.json`, the `svg/` files and the
online caller (`index.html`) automatically, so you don't need to include
those. It's fine if your PR includes them anyway.

## Review

- The owner checks a sample page of the cards, the master sheet and the
  pictures.
- Expect small requests, like making a picture easier to tell apart.
- Once merged, your set appears in the online caller's **Game Setup** gallery
  for everyone. To make a seasonal theme the first-visit game for some months, add it to
  `library/featured.json` (`"by_month": {"2": "valentines"}`).
