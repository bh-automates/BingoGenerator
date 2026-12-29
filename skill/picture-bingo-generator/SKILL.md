---
name: picture-bingo-generator
description: Make printable picture bingo sets (cards, caller's master sheet, calling cards, caller app) for any theme using the BingoGenerator repo and its saved theme library, after a short setup interview.
---

# Picture Bingo Generator

Makes printable picture bingo sets:
- Bingo cards, 2 per letter-size sheet with a cut line.
- A caller's master sheet.
- Cut-apart calling cards that line up over the master sheet.
- A self-contained **caller app**: random calls, auto-timer, read-aloud (letter, pause, name), rotating header scenes, master-board selector, history, undo, and a card checker. Each set has its own `caller.html`, and **`index.html`** is the library caller, which can pick any saved set.

All the code and the theme library live in **github.com/bh-automates/BingoGenerator**:
- `engine/` is generic code.
- `library/<theme>/` holds each theme's pictures, scenes, look, presets and saved `generations/`.
- `docs/WALKTHROUGH.md` explains how it all works.

Run the scripts; don't rewrite them. Reading big files like `icons.py` costs tokens, so only open the parts you are editing.

## 0. Get the code
- Attach the repo (`bh-automates/BingoGenerator`; push access if you'll save back to it) and clone it.
- If the user isn't the repo owner and wants to contribute their set, use **their fork** (`<their-account>/BingoGenerator`) instead. If they don't have a fork yet, they make one on GitHub with **Fork**. See `CONTRIBUTING.md`.
- If the repo can't be reached, use an exported theme zip the user attaches. It has the same layout.
- Run `python3 generate.py list` to see the themes, presets, icons and saved generations.

## 1. Check the library first
If a theme already fits the request, offer the cheapest path before drawing anything:
- **Reprint a saved set:** send its `generations/<name>/` PDFs.
- **Call a saved set:** open `index.html` (the library caller) or the set's own `caller.html`. To rebuild them, run `python3 generate.py index`.
- **See every theme's words and saved sets** in `library/index.json`.
- **New cards, same plan:** `build --config <generation>/settings.json --card-seed <new number> --cards N`.
- **Remix:** another preset, finish, orientation, difficulty or text, using the existing pictures.
- **Extend:** draw only the few new pictures the user wants and add them to a preset.
- **Number bingo:** `standard-bingo` is classic 75-ball bingo with the numbers 1–75 as pictures,
  with categories per column (B 1–15 … O 61–75, in each preset's `categories`) and drawn four ways (presets `classic`, `ball`,
  `fireworks`, `seasons`, each picking a `style`). Any size from 6 to 15 per letter uses the lowest
  numbers of each column. Build with `--no-labels`, since the number is the picture.

## 2. Setup interview (new theme or remix)
Ask with AskUserQuestion, in short rounds. Recommend defaults, but the user decides.

**Round 1: Theme and pictures**
- **Theme / occasion.**
- **Drawing style.** It's fixed once drawn, so ask now. Offer styles that hand-coded SVG does well:
  - flat cartoon clip-art with a dark outline (the house style)
  - bold kids' style
  - thin line art
  - minimal geometric
  - soft flat colors with no outline

  Photo-realistic is not possible. A hand-drawn look is available later as the `sketch` finish.
- **Difficulty:** pictures per letter. Always offer all three levels, including Full bingo:
  - **Quick (7–8 per letter, 35–40 pictures):** shorter games, good for kids. Default 8.
  - **Standard picture bingo (9–12 per letter, 45–60 pictures).**
  - **Full bingo (13–15 per letter, up to 75 pictures):** 15 per letter matches standard 75-ball American bingo (B 1–15 … O 61–75). The longest games, and the most pictures to draw. British 80/90-ball bingo uses differently shaped cards without B-I-N-G-O columns, so it isn't supported.

  Ask in two steps, since AskUserQuestion allows at most 4 options per question:
  1. **Level:** Quick / Standard / Full bingo.
  2. **Exact number** within that level. Label each option with the total number of pictures (e.g. "10 per letter, 50 pictures") and put the recommended one first:
     - Quick: **8** (recommended), 7
     - Standard: **10** (recommended), 9, 11, 12
     - Full bingo: **15** (recommended, true 75-ball), 13, 14

     The user can type any number from 6 to 15 via "Other".

  The number of pictures needed is **5 × that number**. Draw exactly that many; no extras "just in case". If a saved theme has fewer pictures than the chosen level needs (e.g. Christmas has 60, Full bingo needs 75), offer to draw the missing ones in the theme's style and add them to a preset.
- **Picture list.** Brainstorm before drawing:
  - Group candidates into categories.
  - Give each a note on what the picture shows. Abstract words need a concrete symbol (Peace = dove).
  - Flag words that start with B/I/N/G/O.
  - Flag near-duplicates and anything hard to read at 0.6".
  - Have the user approve swaps, and clearly confirm any call you made for them.
  - Show the final list in columns.

**Round 2: Layout and look**
- **Orientation:** landscape (tall cards, square cells, recommended) or portrait (wide cards).
- **Finish:** color, pastel, grayscale (B&W printers), coloring (coloring page) or sketch (hand-drawn wobble).
- **Header title on/off,** plus title, subtitle and FREE text.
- **Header picture on/off,** and which scenes (draw new ones if the theme needs them).
- **Names on the cards on/off.**
- **FREE square on/off.**
- **Colors** for the frame, title and letters.

**Round 3: Plan and quantity**
- **Column plan.** Offer the default first; categories per column is an option, never the default:
  - **Letter lock + A–Z (default):** pictures starting with B/I/N/G/O go in that column (extras beyond
    the column size are picked at random), the rest fill A–Z left to right, and each column is sorted A–Z.
    Ask the two switches separately if the user wants: letter-fixing on/off, A–Z on/off (off = random).
  - **Categories per column:** each column is one category (e.g. B Treats, I Animals, N Nativity,
    G Decorations, O Toys), so players know where to look. If chosen, agree five category names
    (optional; they print under each letter on the caller's master sheet and calling cards) and fill
    each with at least as many pictures as the chosen per-letter count, best first: smaller games take
    the top of each list. A picture can only be in one category. Letter-fixing and A–Z don't apply.
    Number bingo is this plan with unnamed categories (B 1–15 …).
- **Number of cards:** one per player plus spares (default 30). More cards means more ties.
- **Name for the saved set,** e.g. `2026-12-01-classroom-40-cards`.

## 3. Draw (new theme or new pictures only)
- **New theme:** `python3 generate.py new-theme <slug> --name "<Name>"`. Record the drawing style and palette in `theme.json` → `drawing`, the colors in `look`, and the text in `text`. The card title is `text.title` + `text.subtitle`, normally "<Theme name>" + "Picture Bingo". If it's left out, it falls back to the theme's `name` + "Picture Bingo". Never copy another theme's title or FREE-square wording (e.g. "Merry Christmas") into a new theme.
- **Icons** go in `library/<slug>/icons.py`:
  - 100x100 canvas, drawn back to front, theme palette only.
  - The engine adds the shared outline. Use `stroke="none"` for eye dots and highlights.
  - For thick lines, draw the path twice: a wide outline color first, then a narrower fill color on top.
  - One bold subject per icon, readable at 0.6". Keep similar subjects clearly different.
- **Scenes:** 500x188 canvas, pale colors, the middle third kept clear for the title.
- **List the pictures in a preset** in `theme.json`, in priority order. Set `thumb` (the theme's tile picture in the caller's Game Setup), and when a theme has more than one preset give each a short `name` and `note` ("Girl" / "It's a girl"): the gallery shows them.
- **One theme drawn several ways** (same names, different looks): define `STYLES` in `icons.py` and
  give each preset a `style`.
- **One drawing set, several color schemes** (e.g. a boy, girl and surprise baby shower): give each
  preset its own `"look"` (frame, title, letter colors; only the keys it changes), plus `text` and
  `scenes` if they differ. Draw shared pictures in neutral colors.
- **Categories per column** (only if chosen in Round 3): give the preset `"categories"` instead of
  (or as well as) `"icons"`:
  `"categories": {"B": {"name": "Treats", "pictures": ["Candy Cane", …]}, "I": {…}, "N": {…}, "G": {…}, "O": {…}}`.
  The name is optional (`"B": ["1", "2", …]` works too). Each column then takes the first `per_letter`
  pictures of its category in listed order; `generate.py list` shows the categories, and
  `check_library` checks all five letters are there, no picture is in two, and all are drawn.
- **Keep PDFs small:** no `stroke-dasharray` or `opacity` in pictures; use solid strokes and tints.
- **Write five fun facts for every picture** under `facts` in `theme.json`, as a list (the caller shows the next one each round): each a true, kid-friendly line, under about 90 characters, with a Bible reference for faith pictures. Only include facts you're confident are accurate; leave a picture out rather than guess. The caller shows them under the picture (never read aloud).
- **Check:** render a contact sheet (each icon at about 180px with its name, via headless Chrome `--screenshot`), look at it, and fix clipping, overflow or unclear pictures.

## 4. Sample, approve, build, save
1. `python3 generate.py build --theme <slug> [options] --sample`. Render to PNG with `pdftoppm` and check it yourself:
   - Names fit.
   - The scene doesn't hide the title or the border.
   - The columns match the approved plan.
2. Send the sample and wait for approval. Make changes and re-sample as needed.
3. `python3 generate.py build ... --save-as <name>` writes `library/<slug>/generations/<name>/` with `settings.json`, `cards.json` (the record of the cards as printed), `game.json`, `cards.pdf`, `caller_legend.pdf` and `caller.html`, and refreshes `library/index.json`, the `svg/` files and `index.html`. Check a middle page and both legend pages.
4. **Deliver four files** from the generation folder (send them with SendUserFile), and list the final columns in the reply:
   - `cards.pdf` and `caller_legend.pdf`, for printing.
   - `game.json`, the complete game with its pictures built in. Tell the user they can play it right away, with no waiting for the repo to update: open the online caller at **https://bh-automates.github.io/BingoGenerator/**, click **⚙ Game Setup → Open Game File…**, and choose this `game.json`. It also works in any copy of the caller. Once the set is in the repo's library, players can also play on their phones: **⚙ Game Setup → Player Cards** shows a QR code and link that open a digital copy of any card in the set.
   - `caller.html`, this set's own caller page. It works offline; just double-click it.

   Printing tips:
   - Print at "Actual size".
   - Use landscape for landscape cards.
   - Turn on background graphics.

   Optionally, also publish `caller.html` as an artifact so the user can call the game inside Claude. The artifact viewer blocks pop-up dialogs, so the app uses a two-tap New game.
5. **Save to the library.** If this session has push access to the repo (the owner), ask before pushing, then commit the theme pack and generation on a fresh branch and give the user the compare link to open a PR to `main`. After merging, the set appears in the online caller's Game Setup gallery for everyone. A seasonal theme can be the first-visit game for its months: add it to `library/featured.json` (`"by_month": {"2": "<slug>"}`). If the user is working from **their fork**, push the branch there and give them the link to open a pull request to `bh-automates/BingoGenerator`; the owner reviews and merges. If there's no push access to either, skip this step. The delivered `game.json` already lets them play and share the set.
6. **Sharing:** `python3 generate.py export --theme <slug> [--generation <name>]` makes a stand-alone zip (engine + theme + PDFs + RUN_ME.md) that runs without Claude.

## 5. Rules
- **Every card is unique.** Each column draws only from its own letter's pictures in random order, and N has 4 plus FREE. The planner enforces this.
- **White backgrounds on cards.** Letter tiles are outlines, because home printers can fail on big color fills.
- **Calling cards use exactly the master sheet's order and grid,** with tinted backgrounds and checked boxes. The master sheet has empty boxes.
- **Changing the picture list or column plan makes printed cards stale.** Tell the user to reprint cards and legend together.
- **New themes and layouts always get a sample before the full build.**
- **The caller app's card checker relies on `game.json` matching the printed cards.** Each saved set's `cards.json` is the record of what was printed, and the checks hold every rebuild to it: never edit it, and never change seeds or the plan of a saved set; save a new set instead. Always deliver the `game.json` from the same build as the PDFs.
