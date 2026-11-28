# BingoGenerator

Printable **picture bingo** for any theme. One command makes:

- **Bingo cards:** 2 per letter-size sheet with a cut line. Every card is different.
- **Caller's master sheet:** every picture grouped by B‑I‑N‑G‑O, with checkboxes.
- **Calling cards:** cut apart and draw from a hat. They line up over the master sheet, are tinted by letter, and come with pre-checked boxes.

Themes live in a **library**, so a set made once (pictures, scenes, settings
and finished PDFs) is kept and can be reprinted or remixed without redrawing
anything.

## Quick start

Needs Python 3.9+ and Google Chrome (or Chromium). No other installs.

```bash
python3 generate.py list                                  # themes, presets, saved sets
python3 generate.py build --theme christmas --sample      # 1 sheet + legend to preview
python3 generate.py build --theme christmas --cards 40    # full set -> output/christmas/
python3 generate.py build --config library/christmas/generations/2026-11-27-christ-centered-30-cards/settings.json
                                                          # rebuild a saved set exactly
python3 generate.py export --theme christmas              # shareable zip -> dist/
python3 generate.py new-theme easter --name "Easter"      # start a new theme pack
```

## Options (`build --help`)

| Option | Values | Default |
|---|---|---|
| `--theme`, `--preset` | a folder in `library/`; a named picture list inside it | (required); theme's default |
| `--orientation` | `landscape` (tall cards, square cells, name under picture) · `portrait` (wide cards) | landscape |
| `--finish` | `color` · `pastel` · `grayscale` · `coloring` (coloring page) · `sketch` (hand-drawn wobble) | color |
| `--per-letter` | difficulty: 5–12 pictures per letter (7–12 recommended) | 8 |
| `--cards` | how many cards | 30 |
| `--header / --no-header` | title on each card | on |
| `--header-picture / --no-header-picture` | light scene behind the title | on |
| `--fix-letters / --no-fix-letters` | a picture starting with B/I/N/G/O goes in that column | on |
| `--alpha / --no-alpha` | A–Z column plan, left to right, A–Z within each column (off = random) | on |
| `--labels / --no-labels` | names on cards (off = pictures only) | on |
| `--free-space / --no-free-space` | FREE center square | on |
| `--title --subtitle --free-top --free-bottom` | card text | from the theme |
| `--card-seed` | change to get a new set of cards with the same plan | 1225 |
| `--save-as NAME` | keep this run in `library/<theme>/generations/NAME/` | — |
| `--sample` | 1 sheet of cards + legend | — |

## How it's organized

```
generate.py            command line: list / build / export / new-theme
engine/                generic - knows nothing about any theme
  svgkit.py            shared drawing helpers, outline wrapper, finishes
  theme.py             loads a theme pack from library/
  planner.py           B-I-N-G-O column plan + unique random cards
  pages.py             HTML/CSS layouts (landscape, portrait, legend)
  pdf.py               headless Chrome -> PDF
library/
  christmas/           a theme pack
    theme.json         name, text, colors, drawing-style notes, scenes, presets
    icons.py           the pictures (SVG code)
    scenes.py          header landscapes
    generations/       saved sets: settings.json + cards.pdf + caller_legend.pdf
skill/picture-bingo-generator/SKILL.md   the Claude skill that drives all this
docs/WALKTHROUGH.md    how the code works, step by step
```

## Theme library

| Theme | Pictures | Presets | Scenes | Saved sets |
|---|---|---|---|---|
| `christmas` | 60 | `christ-centered`, `classic`, `nativity` | hills, forest, village, bethlehem, pond | `2026-11-27-christ-centered-30-cards` |

To add a theme, either ask Claude (with the skill) to make one or run `new-theme`
and draw the icons yourself. See `docs/WALKTHROUGH.md`.

## Sharing

- **People who just want to play:** send the PDFs in a generation folder.
- **People who want to make their own cards without Claude:** run
  `python3 generate.py export --theme <slug> [--generation <name>]`. You get a
  zip with the engine, that one theme and its saved sets, plus a `RUN_ME.md`.
- **Claude users:** install `skill/picture-bingo-generator/` as a skill. It
  pulls this repo, runs the setup interview, and saves new themes back here.

## Printing tips

- Print at **Actual size** (not "Fit").
- Print cards in **landscape** when the orientation is landscape.
- Turn on **background graphics** so the calling-card tints print.
