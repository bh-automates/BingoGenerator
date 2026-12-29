"""Caller app: self-contained HTML that runs a bingo game.

Two flavors, one template:
  * per-set   library/<theme>/generations/<set>/caller.html  - one game built in
  * library   index.html (repo root) - every saved set built in, with a
              Theme -> Saved set picker, plus "Open game file..." to load any game.json

Everything is embedded as JSON, so it works offline, from a USB stick, as a
Claude artifact, or on GitHub Pages. Data shape:
  {"themes": {slug: {name, icons:{name: svg}, scenes:[svg], scene_names:[...]}},
   "games":  [{id, label, theme, title, subtitle, free_space, free_top, columns, cards, ...}],
   "library": true/false}

Features: random calls (button / SPACE / auto-timer), read-aloud with a pause
between the letter and the name, themed header that moves to the next scene
each new game, master board you can click to mark by hand, history, undo,
two-tap new game, card checker with bingo detection, state kept per game.
"""
import json
import os
import urllib.parse

from . import source
from .planner import LETTERS, card_rows

# UI icons: 24x24 line icons (stroke = currentColor), so they match the text
# colour and look the same on every device (emoji/symbol glyphs don't).
UI_ICONS = {
    "keyboard": '<rect x="2.5" y="6" width="19" height="12" rx="2.5"/><path d="M6.5 10h.01M10 10h.01M13.5 10h.01M17 10h.01M7.5 14h9"/>',
    "qr": '<rect x="3.5" y="3.5" width="6" height="6" rx="1"/><rect x="14.5" y="3.5" width="6" height="6" rx="1"/><rect x="3.5" y="14.5" width="6" height="6" rx="1"/><path d="M14.5 14.5h2.5v2.5M20.5 14.5v.01M14.5 20.5h.01M17.5 20.5h3v-3"/>',
    "copy": '<rect x="8.5" y="8.5" width="12" height="12" rx="2"/><path d="M15.5 8.5V5.5a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h3"/>',
    "share": '<path d="M12 3v12M7.5 7.5 12 3l4.5 4.5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/>',
    "shuffle": '<path d="M3 7h4c4 0 6 10 10 10h4M18 14l3 3-3 3"/><path d="M3 17h4c1.6 0 2.8-1.6 3.9-3.6M13.1 9.6C14.2 7.6 15.4 7 17 7h4M18 4l3 3-3 3"/>',
    "play": '<path d="M7 4.5v15l12-7.5z"/>',
    "pause": '<path d="M8 5v14M16 5v14"/>',
    "undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    "restart": '<path d="M3 12a9 9 0 1 0 2.6-6.4L3 8"/><path d="M3 3v5h5"/>',
    "gear": '<path d="M10.3 4.3c.4-1.8 3-1.8 3.4 0a1.7 1.7 0 0 0 2.6 1.1c1.5-.9 3.3.8 2.4 2.4a1.7 1.7 0 0 0 1 2.5c1.8.4 1.8 3 0 3.4a1.7 1.7 0 0 0-1 2.6c.9 1.5-.9 3.3-2.4 2.4a1.7 1.7 0 0 0-2.6 1c-.4 1.8-3 1.8-3.4 0a1.7 1.7 0 0 0-2.6-1c-1.5.9-3.3-.9-2.4-2.4a1.7 1.7 0 0 0-1-2.6c-1.8-.4-1.8-3 0-3.4a1.7 1.7 0 0 0 1-2.5c-.9-1.6.9-3.3 2.4-2.4a1.7 1.7 0 0 0 2.6-1.1z"/><circle cx="12" cy="12" r="3"/>',
    "info": '<circle cx="12" cy="12" r="9.5"/><path d="M12 16v-4.5"/><path d="M12 8h.01"/>',
    "printer": '<path d="M6 9V3h12v6"/><path d="M6 18H4.5A2.5 2.5 0 0 1 2 15.5v-4A2.5 2.5 0 0 1 4.5 9h15a2.5 2.5 0 0 1 2.5 2.5v4a2.5 2.5 0 0 1-2.5 2.5H18"/><path d="M6 14h12v7H6z"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<circle cx="12" cy="12" r="9.5"/><path d="m8 12.5 2.8 2.8L16.5 9.5"/>',
    "upload": '<path d="M21 15v3.5a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 18.5V15"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
    "external": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v5.5a2.5 2.5 0 0 1-2.5 2.5h-10A2.5 2.5 0 0 1 3 18.5v-10A2.5 2.5 0 0 1 5.5 6H11"/>',
    "install": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "present": '<rect x="2.5" y="4" width="19" height="12.5" rx="2"/><path d="M8 20.5h8M12 16.5v4"/>',
    "full": '<path d="M8 3H5a2 2 0 0 0-2 2v3M21 8V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3M16 21h3a2 2 0 0 0 2-2v-3"/>',
    "full-exit": '<path d="M8 3v3a2 2 0 0 1-2 2H3M21 8h-3a2 2 0 0 1-2-2V3M3 16h3a2 2 0 0 1 2 2v3M16 21v-3a2 2 0 0 1 2-2h3"/>',
    "present-x": '<rect x="2.5" y="4" width="19" height="12.5" rx="2"/><path d="M8 20.5h8M12 16.5v4M9.5 7.75l5 5M14.5 7.75l-5 5"/>',
    "trophy": '<path d="M8 21h8M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5.5h3V7a3 3 0 0 1-3 3M7 5.5H4V7a3 3 0 0 0 3 3"/>',
    "sliders": '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
    "volume": '<path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/>',
    "help": '<circle cx="12" cy="12" r="9.5"/><path d="M9.6 9.2a2.5 2.5 0 1 1 3.4 2.3c-.6.3-1 .8-1 1.5v.5"/><path d="M12 17h.01"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "eye-off": '<path d="M10.6 5.1A10.6 10.6 0 0 1 12 5c6.4 0 10 7 10 7a17.5 17.5 0 0 1-2.6 3.6M6.6 6.6A17.4 17.4 0 0 0 2 12s3.6 7 10 7a9.7 9.7 0 0 0 5.4-1.6"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/><path d="m3 3 18 18"/>',
    "bell": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10.3 20a1.9 1.9 0 0 0 3.4 0"/>',
}


def icon(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{UI_ICONS[name]}</svg>'


def app_icon_svg(maskable=False):
    """The app's own icon (favicon, home-screen icon): a bingo ball with a slab-serif B."""
    bg = '<rect width="512" height="512" fill="#C8102E"/>' if maskable else '<rect width="512" height="512" rx="112" fill="#C8102E"/>'
    r = 150 if maskable else 168          # maskable icons get cropped to a circle - keep inside the safe zone
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">' + bg +
            f'<circle cx="256" cy="256" r="{r}" fill="#fff"/>'
            f'<circle cx="256" cy="256" r="{r - 36}" fill="none" stroke="#1E7B3A" stroke-width="16"/>'
            f'<text x="256" y="{256 + r * 0.39:.0f}" text-anchor="middle" font-family="Bitter, Georgia, serif" font-weight="900" '
            f'font-size="{r * 1.17:.0f}" fill="#C8102E">B</text></svg>')


def _mask(inner):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg) + '")'


STAR_MASK = 'url("data:image/svg+xml,' + urllib.parse.quote(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="m12 2 3 6.6 7.2.8-5.4 4.9 1.5 7.1L12 17.8 5.7 21.4l1.5-7.1L1.8 9.4 9 8.6z"/></svg>') + '")'



def _preset_meta(theme, cfg):
    return (theme.meta.get("presets") or {}).get(cfg.get("preset")) or {}


def game_data(cfg, theme, groups, cards, set_name=None, files=None):
    """The 'database' record for one saved set (also written as game.json).
    files: {"cards": "library/.../cards.pdf", "legend": ..., "folder": "library/..."} (repo-relative)."""
    look = theme.look()
    names = sorted({n for L in LETTERS for n in groups[L]})
    scenes = [s for s in (cfg["scenes"] if cfg["header_picture"] else []) if s in theme.scenes]
    return {
        "files": files or {},
        # the drawings travel with the game, so any caller page can open this file
        "assets": {"name": theme.meta.get("name", theme.slug),
                   "icons": {n: theme.icon_svg(n, cfg["finish"], cfg.get("style")) for n in names},
                   "scenes": [theme.scene_svg(sc, f"{theme.slug}_{i}", cfg["finish"]) for i, sc in enumerate(scenes)],
                   "scene_names": scenes},
        "id": f"{theme.slug}/{set_name or 'unsaved'}",
        "label": set_name or "Unsaved set",
        # the set's style within its theme, for the Game Setup gallery ("Girl", "Bingo Balls")
        "preset": cfg.get("preset"), "set_name": _preset_meta(theme, cfg).get("name", ""),
        "set_note": _preset_meta(theme, cfg).get("note", ""),
        "theme": theme.slug, "theme_name": theme.meta.get("name", theme.slug),
        "title": cfg["title"], "subtitle": cfg["subtitle"],
        "free_space": cfg["free_space"], "free_top": cfg["free_top"], "free_bottom": cfg["free_bottom"],
        # one short fun fact per picture (shown in presenter mode, never read aloud)
        # facts may be one string or a list (one per round); always stored as a list
        "facts": {n: (f if isinstance(f, list) else [f]) for n in names
                  for f in [theme.meta.get("facts", {}).get(n)] if f},
        # category names per column (categories per column only; empty when none)
        "categories": {L: v["name"] for L, v in (cfg.get("_categories") or {}).items() if v["name"]},
        "finish": cfg["finish"], "style": cfg.get("style"), "scenes": list(cfg["scenes"]) if cfg["header_picture"] else [],
        "letters": list(LETTERS), "letter_colors": look["letter_colors"],
        "colors": {k: look[k] for k in ("frame_outer", "frame_inner", "title_color", "subtitle_color",
                                        "free_top_color", "free_bottom_color")},
        "fonts": {"title": look["title_font"], "free_bottom": look["free_bottom_font"]},
        "header": cfg["header"], "labels": cfg["labels"],
        "columns": groups,
        "cards": [[cell for row in card_rows(c, cfg["free_space"]) for cell in row] for c in cards],
    }


def art_key(g):
    """'color', or 'ball/color' for a theme drawn several ways. Must match artKey() in the page."""
    f = g.get("finish") or "color"
    return f"{g['style']}/{f}" if g.get("style") else f


def _theme_block(theme, games):
    """Pictures and header scenes for one theme, kept per art style ("finish", plus the drawing
    "style" for themes drawn several ways), so sets of the same theme drawn in different styles
    each show their own look (matching their PDFs). Key: art_key() here, artKey() in the page."""
    art = {}
    for g in games:
        f = g.get("finish", "color")
        a = art.setdefault(art_key(g), {"icons": {}, "scenes": {}})
        for L in g["letters"]:
            for n in g["columns"][L]:
                if n not in a["icons"]:
                    a["icons"][n] = theme.icon_svg(n, f, g.get("style"))
        for s in g.get("scenes", []):
            if s in theme.scenes and s not in a["scenes"]:
                k = art_key(g).replace("/", "_")
                a["scenes"][s] = theme.scene_svg(s, f"{theme.slug}_{k}_{len(a['scenes'])}", f)
    # the theme's tile picture in the Game Setup gallery: theme.json "thumb", drawn like its first set
    g0 = games[0] if games else {}
    names = theme.style_icons(g0.get("style"))
    tn = theme.meta.get("thumb")
    if tn not in names:
        tn = next((n for L in g0.get("letters", []) for n in g0["columns"][L]), None)
    thumb = theme.icon_svg(tn, g0.get("finish", "color"), g0.get("style")) if tn else ""
    return {"name": theme.meta.get("name", theme.slug), "art": art, "thumb": thumb, "thumb_name": tn or ""}


QR_JS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "qr.js"), encoding="utf-8").read().split("if (typeof module")[0]


def pattern_glyph(cells):
    """A tiny 5x5 picture of a winning pattern, for the Win with list."""
    on = ' class="on"'
    rects = "".join('<rect x="%g" y="%g" width="3.2" height="3.2" rx=".6"%s/>' % (1 + (i % 5) * 4, 1 + (i // 5) * 4, on if i in cells else "")
                    for i in range(25))
    return f'<svg class="pat" viewBox="0 0 21 21" aria-hidden="true">{rects}</svg>'


# The win patterns: ONE table, one row per pattern. Every place a pattern shows up is made from
# its row, so they can't drift apart:
#   id     the tile's checkbox in Game Settings > Win With (also its name in the saved choices)
#   key    its word in a player link (?win=line,x) and in {{p:key}} in the template
#   name   on the tile and the Winners tab      says  in messages ("Card 7 has an X")
#   tip    the tile's hover text                on    ticked the first time the app is opened
#   cells  the squares, numbered 0-24 left to right, top to bottom: the tile's little picture
#          lights them and the app judges them
#   any_line  only Line: the picture shows `cells` (the middle row), and any row, column or
#          diagonal wins
# A new pattern is a new row here: the tile, its picture, the player link and the messages follow
# (tests/ui/patterns.js then checks its picture against the squares judged). Only Line's "2 lines"
# wording and its any-row-column-or-diagonal rule (LINES, in the page) live outside this table.
WIN_PATTERNS = [
    {"id": "winLine", "key": "line", "name": "Line", "says": "a line", "tip": "A row, column or diagonal",
     "cells": [10, 11, 12, 13, 14], "any_line": True, "on": True},
    {"id": "winCorners", "key": "corners", "name": "Four Corners", "says": "Four Corners", "tip": "The four corner squares",
     "cells": [0, 4, 20, 24]},
    {"id": "winX", "key": "x", "name": "X", "says": "an X", "tip": "Both diagonals",
     "cells": [0, 6, 12, 18, 24, 4, 8, 16, 20]},
    {"id": "winPlus", "key": "plus", "name": "Plus", "says": "a Plus", "tip": "Middle row and middle column",
     "cells": [10, 11, 12, 13, 14, 2, 7, 17, 22]},
    {"id": "winFrame", "key": "frame", "name": "Picture Frame", "says": "a Picture Frame", "tip": "The outside edge",
     "cells": [i for i in range(25) if i // 5 in (0, 4) or i % 5 in (0, 4)]},
    {"id": "winAll", "key": "cover", "name": "Cover All", "says": "Cover All", "tip": "Every square",
     "cells": list(range(25))},
]


def win_tiles():
    """The Win With tiles in Game Settings, one per row of WIN_PATTERNS."""
    return "\n".join(
        '          <label class="ptile" title="%s"><input type="checkbox" id="%s"%s>%s<span>%s</span></label>'
        % (w["tip"], w["id"], " checked" if w.get("on") else "", pattern_glyph(set(w["cells"])), w["name"])
        for w in WIN_PATTERNS)


def caller_html(games_by_theme, library=False, source=None, page_dir="", pwa=False, featured=None):
    """games_by_theme: list of (Theme, [game_data, ...]). library=True shows the Game Setup theme gallery.
    source: {"repo": url or None, "updated": "YYYY-MM-DD"} shown in the page's Source line."""
    data = {"themes": {}, "games": [], "library": library, "source": source or {}, "page_dir": page_dir, "pwa": pwa,
            "featured": featured or {}}   # the first-visit game by month (library/featured.json)
    for theme, games in games_by_theme:
        data["themes"][theme.slug] = _theme_block(theme, games)
        data["games"].extend({k: v for k, v in g.items() if k != "assets"} for g in games)  # pictures stored once per theme
    payload = json.dumps(data).replace("</", "<\\/")
    g0 = data["games"][0]
    title = "Picture Bingo — Caller" if library else f'{g0["title"]} {g0["subtitle"]} — Caller'
    head = FAVICON.replace("__FAV__", "data:image/svg+xml," + urllib.parse.quote(app_icon_svg()))
    if pwa:   # the library caller on GitHub Pages can be installed as an app
        head += PWA_HEAD
    html = TEMPLATE
    for name in UI_ICONS:
        html = html.replace("{{i:" + name + "}}", icon(name))
    html = html.replace("__WIN_TILES__", win_tiles())
    for w in WIN_PATTERNS:   # the same little pictures anywhere else the template asks for one
        html = html.replace("{{p:" + w["key"] + "}}", pattern_glyph(set(w["cells"])))
    return (html.replace("__HEAD__", head).replace("__CK__", _mask(UI_ICONS["check"])).replace("__STAR__", STAR_MASK)
                .replace("__ICONS__", json.dumps(UI_ICONS)).replace("__QR__", QR_JS)
                .replace("__WINS__", json.dumps([{k: v for k, v in w.items() if k != "tip"} for w in WIN_PATTERNS])).replace("__DATA__", payload).replace("__TITLE__", title))


FAVICON = '<link rel="icon" href="__FAV__">\n'
PWA_HEAD = ('<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#C8102E">\n'
            '<link rel="apple-touch-icon" href="app/apple-touch-icon.png">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Bingo Caller">\n')


# Parts of the page that have not moved to src/ yet (the move goes one stage at a time). src/order.txt
# names them as @rest-1, @rest-2 ... in the place each one sits in the page.
STILL_HERE = {
"rest-1": r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>__TITLE__</title>
__HEAD__<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Bitter:wght@900&family=Fira+Sans:wght@500&family=Inter:wght@400;500;600;700;800&family=Lora:ital,wght@0,700;1,400&display=swap">
<style>
""",
"rest-2": r"""</style></head>
<body>
<section class="player" id="player" hidden aria-label="Your bingo card">
  <div class="p-side">
    <div class="p-top">
      <div class="p-cbtns" role="group" aria-label="Your cards">
        <button class="btn" id="pCardBtn" type="button" aria-haspopup="dialog">Card #</button>
        <button class="btn" id="pCardBtn2" type="button" aria-haspopup="dialog" hidden>Card #</button>
      </div>
      <span class="p-win" id="pWin"></span>
      <button class="btn iconbtn" id="pMenuBtn" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="pMenu" aria-label="Card Options" title="Card Options">{{i:sliders}}<span class="lbl">Options</span></button>
    </div>
    <div class="p-bingo" id="pBingo" hidden role="status" aria-live="assertive"></div>
    <p class="p-note" id="pNote">Tap a picture when the caller calls it. Double tap again to unmark it.</p>
  </div>
  <div class="p-cards" id="pCards"><div class="p-card" id="pCard" data-slot="0"></div><div class="p-card" id="pCard2" data-slot="1"></div></div>
  <div class="p-menu" id="pMenu" hidden role="menu" aria-label="Card Options">
    <button class="btn p-mrow" id="pFull" type="button">{{i:full}}<span>Full Screen</span></button>
    <button class="btn p-mrow p-land" id="pAdd2" type="button">{{i:copy}}<span>Add a Second Card</span></button>
    <button class="btn p-mrow" id="pDrop2" type="button" hidden>{{i:x}}<span id="pDrop2L">Remove Second Card</span></button>
    <label class="srow p-mrow"><span class="stext"><span class="sname">Card Title &amp; Picture</span><span class="shint">Off makes room for bigger squares sideways</span></span><input type="checkbox" class="switch" id="pHead" checked></label>
    <button class="btn warn p-mrow" id="pClear" type="button">{{i:restart}}<span class="rl"><span class="ra">Clear Marks</span><span class="rb">Clear All?</span></span></button>
  </div>
  <div class="p-pick" id="pPick" hidden role="dialog" aria-modal="true" aria-labelledby="pPickT">
    <div class="p-pick-in">
      <h2 id="pPickT">Choose Your Card</h2>
      <p id="pPickP">Use the number on your printed card or the one the caller gave you, or pick one at random.</p>
      <div class="p-nums" id="pNums"></div>
      <div class="p-pick-btns"><button class="btn primary" id="pRandom" type="button" style="width:auto">{{i:shuffle}}Random Card</button><button class="btn" id="pPickX" type="button">Cancel</button></div>
    </div>
  </div>
</section>
<div class="sr" id="live" aria-live="assertive"></div>
<div class="stage" id="stage" hidden aria-label="Bingo caller">
  <div class="s-top" id="sTop">
    <div class="words"><div class="ttl"><h1 id="sT"></h1><span id="sSt"></span></div><div class="s-hcount" id="sCountTop"></div></div>
    <div class="s-tools">
      <button class="btn ghost round" id="sHelp" type="button" aria-label="Keyboard Shortcuts" title="Keyboard Shortcuts (? or /)">{{i:keyboard}}</button>
      <button class="btn" id="sCtl" type="button" aria-expanded="false" aria-controls="sDrawer">{{i:sliders}}<span class="lbl">Controls</span></button>
      <button class="btn" id="sFull" type="button" aria-label="Full Screen" title="Full Screen (F)">{{i:full}}<span class="lbl">Full Screen</span></button>
    </div>
  </div>
  <div class="s-drawer" id="sDrawer" hidden>
    <div class="dtools"><button class="btn ghost round dx" id="sDrawerX" type="button" aria-label="Close Controls" title="Close Controls">{{i:x}}</button><button class="btn ghost round dgear" id="sSetupG" type="button" aria-controls="info" aria-label="Game Setup" title="Game Setup (E)">{{i:gear}}</button></div>
    <div class="dbody" id="sDrawerBody">
    <div class="dcol"><h3><button type="button" class="tog" data-sec="call" aria-expanded="true"><span class="tri"></span>Call Settings</button></h3><div id="dCall">
      <div class="secbody" id="callBody">
        <div class="srow">
          <label class="stext" for="auto"><span class="sname">Auto-Call<span class="kh" aria-hidden="true">A</span></span><span class="shint">Calls the next picture on a timer</span></label>
          <button class="chip" id="secsChip" type="button" aria-expanded="false" aria-controls="secsPick" title="How often to call">Every 6s<span class="chev">▾</span></button>
          <input type="checkbox" class="switch" id="auto" aria-label="Auto-Call">
        </div>
        <div class="spick" id="secsPick" hidden>
          <div class="shint">Call every</div>
          <div class="qsecs" id="qsecs"><button type="button" data-s="4">4s</button><button type="button" data-s="6">6s</button><button type="button" data-s="8">8s</button><button type="button" data-s="10">10s</button><button type="button" data-s="15">15s</button></div>
          <div class="rng"><input type="range" id="secs" min="3" max="15" value="6" aria-label="Seconds between calls"><span id="secsv">6s</span></div>
        </div>
        <div class="srow">
          <label class="stext" for="speak"><span class="sname">Read Calls Aloud<span class="kh" aria-hidden="true">V</span></span><span class="shint" id="speakHint">Says the letter, then the picture</span></label>
          <button class="chip" id="voiceBtn" type="button" aria-expanded="false" aria-controls="voice">{{i:sliders}}Voice</button>
          <input type="checkbox" class="switch" id="speak" checked aria-label="Read Calls Aloud">
        </div>
        <div class="voice" id="voice" hidden>
          <label>Voice<select id="voiceSel"><option value="">Browser default</option></select><span class="shint" id="voiceNote">Loading voices…</span></label>
          <label>Speed<span class="rng"><input type="range" id="rate" min="0.6" max="1.3" step="0.05" value="0.9"><span id="rateV">0.9×</span></span></label>
          <label>Pause Between Letter and Picture<span class="rng"><input type="range" id="gap" min="0.2" max="1.5" step="0.1" value="0.5"><span id="gapV">0.5 s</span></span></label>
          <div><button class="btn sm" id="voiceTest" type="button">{{i:volume}}Test Voice</button></div>
        </div>
        <label class="srow" id="factsLine"><span class="stext"><span class="sname">Fun Facts<span class="kh" aria-hidden="true">S</span></span><span class="shint">Shown under the picture, never read aloud</span></span><input type="checkbox" class="switch" id="showFacts" checked></label>
        <label class="srow presenter-only"><span class="stext"><span class="sname">Show Bingo Count<span class="kh" aria-hidden="true">B</span></span><span class="shint">The bingos pill in the top bar</span></span><input type="checkbox" class="switch" id="sShowCount" checked></label>
        <label class="srow"><span class="stext"><span class="sname">Chime on Bingo<span class="kh" aria-hidden="true">C</span></span><span class="shint">Sound and banner when a card wins</span></span><input type="checkbox" class="switch" id="chime" checked></label>
        <label class="srow presenter-only"><span class="stext"><span class="sname">Bingo Pop-Up<span class="kh" aria-hidden="true">P</span></span><span class="shint">Confetti and the winning card fill the screen; off shows a small banner</span></span><input type="checkbox" class="switch" id="sBingoPop"></label>
      </div>
</div></div>
    <div class="dcol"><h3><button type="button" class="tog" data-sec="game" aria-expanded="true"><span class="tri"></span>Game Settings</button></h3><div id="dGame">
      <div class="secbody" id="gameBody">
        <div class="sublbl">Win With <span>· pick one or more</span></div>
        <div class="wins" id="winsBox">
__WIN_TILES__
        </div>
        <label class="srow presenter-only"><span class="stext"><span class="sname">Dark Mode<span class="kh" aria-hidden="true">D</span></span><span class="shint">Easier on the eyes in a dim room or on a TV</span></span><input type="checkbox" class="switch" id="sDark"></label>
        <div class="presenter-only d-players"><button class="btn" id="dQr" type="button" title="Player Cards QR Code (R)">{{i:qr}}Player Cards QR Code <span class="kh" aria-hidden="true">R</span></button></div>
        <div class="row gbtns">
          <button class="btn" id="undo" type="button">{{i:undo}}Undo Last Call <span class="kh">Z</span></button>
          <button class="btn warn" id="reset" type="button" aria-label="New Game">{{i:restart}}<span class="rl"><span class="ra">New Game</span><span class="rb">Clear Boards?</span></span> <span class="kh">Q</span></button>
        </div>
        <div class="presenter-only d-players d-setup"><button class="btn" id="sSetup" type="button" aria-expanded="false" aria-controls="info" title="Game Setup (E)">{{i:gear}}Game Setup <span class="kh" aria-hidden="true">E</span></button></div>
      </div>
</div></div>
    </div>
  </div>
  <div class="s-main">
    <div class="s-now" id="sNow"></div>
    <div class="s-recent" id="sRecent" aria-label="Recent calls"></div>
    <div class="s-side">
      <div class="s-tabs"><div class="s-seg" role="group" aria-label="Show"><button type="button" id="sViewBoard" aria-pressed="true">Master</button><button type="button" id="sViewCalled" aria-pressed="false">Called</button><button type="button" id="sViewCards" aria-pressed="false">Cards</button><button type="button" id="sViewWins" aria-pressed="false">Winners</button></div><button type="button" class="eye" id="sEye" aria-pressed="true" aria-label="Hide this panel" title="Show / hide this panel">{{i:eye}}</button></div>
      <div class="s-status" id="sStatus"></div>
    </div>
  </div>
  <div class="s-tip" id="sTip" hidden></div>
  <div class="s-card" id="sCard" hidden role="dialog" aria-modal="true" aria-labelledby="sCardT"><div class="confetti" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><div class="s-card-in"><button class="btn ghost round closex" id="sCardX" type="button" aria-label="Close This Card">{{i:x}}</button><div class="s-bigb" aria-hidden="true">BINGO!</div><h3 id="sCardT"></h3><div id="sCardMini"></div><div class="verdict" id="sCardV"></div><button class="btn primary" id="sCardBack" type="button">Back to Calling</button></div></div>
  <div class="s-bar">
    <button class="btn primary" id="sNext" type="button" aria-label="Call Next, hold for Auto-Call" title="Call Next (Space) · hold 3 s for Auto-Call"><span class="nx"><span id="sNextL">Call Next</span><span class="nsub" aria-hidden="true"><span class="off">Hold for Auto</span><span class="on">Hold to Stop</span></span></span> <span class="kh">Space</span></button>
    <button class="pausebtn btn iconbtn" id="sPause" type="button" hidden aria-label="Pause Auto-Call" title="Pause / Resume Auto-Call (X)">{{i:pause}}</button>
    <button class="btn iconbtn" id="sUndo" type="button" aria-label="Undo Last Call (hold for New Game)" title="Undo Last Call (Z) · hold 3 s to clear all"><span class="uu">{{i:undo}}</span><span class="ur" aria-hidden="true">{{i:restart}}</span><span class="ux" aria-hidden="true"><span class="ul">Hold for Reset</span><span class="usub">Tap to Undo</span></span></button>
    <div class="countdown" id="sCd" hidden><div class="track"><div class="fill"></div></div><span class="cdText"></span></div>
  </div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<div class="snack" id="snack" role="status"><span id="snackText"></span></div>
<div class="help" id="help" hidden role="dialog" aria-modal="true" aria-label="Keyboard Shortcuts">
  <div class="card">
    <button class="btn ghost round closex" id="helpX" type="button" aria-label="Close">{{i:x}}</button>
    <h3>Keyboard Shortcuts</h3>
    <table>
      <tr><td><kbd>Space</kbd> or <kbd>N</kbd></td><td>Call the next picture</td></tr>
      <tr class="kgrp"><th colspan="2">Game and Menus</th></tr>
      <tr><td><kbd>Q</kbd></td><td>New Game (asks first; Q again clears)</td></tr>
      <tr><td><kbd>W</kbd></td><td>Controls (settings)</td></tr>
      <tr><td><kbd>E</kbd></td><td>Game Setup (set, printing, info)</td></tr>
      <tr><td><kbd>R</kbd></td><td>Player Cards QR Code (big, for the room to scan)</td></tr>
      <tr><td><kbd>?</kbd> or <kbd>/</kbd></td><td>This list</td></tr>
      <tr><td><kbd>Esc</kbd></td><td>Close a pop-up, Controls or Game Setup; leave Full Screen</td></tr>
      <tr class="kgrp"><th colspan="2">Screen</th></tr>
      <tr><td><kbd>A</kbd></td><td>Auto-Call on / off (or hold Call Next 3s)</td></tr>
      <tr><td><kbd>S</kbd></td><td>Fun Facts on / off</td></tr>
      <tr><td><kbd>D</kbd></td><td>Dark Mode on / off</td></tr>
      <tr><td><kbd>F</kbd></td><td>Full Screen (TV / projector)</td></tr>
      <tr class="kgrp"><th colspan="2">Calling</th></tr>
      <tr><td><kbd>Z</kbd></td><td>Undo the last call (hold button 3s to clear all)</td></tr>
      <tr><td><kbd>X</kbd></td><td>Pause / Resume Auto-Call</td></tr>
      <tr><td><kbd>C</kbd></td><td>Chime on Bingo on / off</td></tr>
      <tr><td><kbd>V</kbd></td><td>Read Calls Aloud on / off</td></tr>
      <tr><td><kbd>B</kbd></td><td>Show Bingo Count on / off</td></tr>
      <tr><td><kbd>P</kbd></td><td>Bingo Pop-Up on / off</td></tr>
      <tr class="kgrp"><th colspan="2">Tabs</th></tr>
      <tr><td><kbd>1</kbd></td><td>Master</td></tr>
      <tr><td><kbd>2</kbd></td><td>Called</td></tr>
      <tr><td><kbd>3</kbd></td><td>Cards</td></tr>
      <tr><td><kbd>4</kbd></td><td>Winners</td></tr>
      <tr><td><kbd>5</kbd></td><td>Show / hide the tabs panel</td></tr>
      <tr><td><kbd>`</kbd> or <kbd>~</kbd></td><td>Cycle through 1–5</td></tr>
    </table>
  </div>
</div>
<div class="help" id="clearAsk" hidden role="alertdialog" aria-modal="true" aria-labelledby="clearAskT">
  <div class="card">
    <button class="btn ghost round closex" id="clearAskX" type="button" aria-label="Close">{{i:x}}</button>
    <h3 id="clearAskT">Clear the Boards?</h3>
    <p style="margin:0 0 14px;color:var(--muted);font-size:15px">This clears every call and starts a new game. Press <kbd>Q</kbd> again, or:</p>
    <div class="row"><button class="btn warn" id="clearAskGo" type="button" style="background:var(--outer-deep);border-color:var(--outer-deep);color:#fff">{{i:restart}}Clear Boards</button><button class="btn" id="clearAskNo" type="button">Cancel</button></div>
  </div>
</div>
<div class="qrbig" id="qrBig" hidden role="dialog" aria-modal="true" aria-labelledby="qrBigT">
  <button class="btn ghost round closex" id="qrBigX" type="button" aria-label="Close">{{i:x}}</button>
  <div id="qrBigCode"></div>
  <div class="words"><h2 id="qrBigT"></h2><p>Scan to get a bingo card on your phone</p><p id="qrBigSub" style="font-weight:500;font-size:clamp(13px,1.4vw,18px)"></p></div>
</div>
<section class="info" id="info" hidden role="dialog" aria-label="Game Setup">
  <button class="btn ghost round closex" id="infoX" type="button" aria-label="Close Game Setup">{{i:x}}</button>
  <div class="info-in">
    <div class="panel print">
      <h2 style="margin-top:0">Game Setup</h2>
      <div class="pick" id="pick" hidden>
        <span hidden><select id="themeSel" aria-label="Theme"></select><select id="setSel" aria-label="Set"></select></span>
        <div class="gal-h">Choose a game</div>
        <div class="gal" id="gal" role="group" aria-label="Theme"></div>
        <div class="setbox" id="setBox" role="group" aria-label="Set"></div>
      </div>
      <span class="pick" id="fixed" hidden>
        <span class="field"><span class="lbl">Theme</span><span class="val" id="themeVal"></span></span>
        <span class="field"><span class="lbl">Version</span><span class="val" id="setVal"></span></span>
      </span>
      <div class="note">Pick the set that matches the cards you printed. Each set keeps its own calls.</div>
      <div class="glink" id="gameLinkRow" hidden><button class="btn" id="gameLink" type="button">{{i:copy}}<span>Copy Link to This Game</span></button><span class="note">Opens this caller on this exact game, for a co-host or another screen. Guests join with Player Cards below.</span></div>
      <h2>Player Cards</h2>
      <div class="pl-row">
        <div class="pl-qr" id="plQr" role="button" tabindex="0" title="Show this QR code big" aria-label="Show the player QR code big"></div>
        <div>
          <div class="note" id="plNote" style="margin:0">Players scan this to open a card from this set on their phone. They tap pictures as you call them, and their phone shows BINGO when they win, using your Win With choices.</div>
          <div class="pl-btns"><button class="btn" id="plBig" type="button">{{i:qr}}Show Big</button><button class="btn" id="plCopy" type="button">{{i:copy}}Copy Link</button><button class="btn" id="plShare" type="button" hidden>{{i:share}}Share</button></div>
        </div>
      </div>
      <div id="installWrap" hidden>
      <h2>Use as an App</h2>
        <button class="btn" id="installBtn" type="button" hidden>{{i:install}}Install App</button>
        <p class="note" id="installNote" style="margin:8px 0 0">In Chrome or Edge, use <b>Install App</b> or the browser menu’s <b>Install</b>; on iPhone or iPad, tap <b>Share → Add to Home Screen</b>. It then opens full-screen and works offline.</p>
      </div>
      <h2>Print This Set</h2>
      <div class="btns" id="printBtns"></div>
      <div class="note" id="noPrint" hidden>No PDFs are recorded for this set.</div>
      <a class="folder" id="folderLink" target="_blank" rel="noopener" hidden>View This Set’s Folder on GitHub{{i:external}}</a>
      <div class="note">Print at “Actual size”. Cards print landscape; turn on background graphics for the calling-card tints.</div>
    </div>
    <div class="panel make">
      <h2 style="margin-top:0">Make Your Own Set</h2>
      <p class="note">Every set is a <b>game.json</b> file (all the cards, the column plan and the pictures) plus printable PDFs. Load any game.json here with <b>Open Game File…</b></p>
      <details><summary><span class="st">Easiest: Ask Claude<span class="sub">Any theme, no coding</span></span></summary>
        <p class="note">In Claude, just ask, for example <i>“Use the picture bingo generator to make an Easter set for 25 kids.”</i></p>
        <p class="note">Claude asks a few setup questions (theme, drawing style, difficulty, layout), brainstorms the picture list with you, shows a sample, then makes the PDFs, the game.json and a caller page.</p>
        <h3>First Time? Add the Skill Once</h3>
        <ol class="note">
          <li>Download the <a id="skillZip" target="_blank" rel="noopener">Picture Bingo skill (.zip)</a>.</li>
          <li>Make sure <b>Settings → Capabilities → Code execution and file creation</b> is on.</li>
          <li>Go to <b>Customize → Skills</b>, click <b>+</b> → <b>Create skill</b> → <b>Upload a skill</b>, and choose the zip.</li>
        </ol>
      </details>
      <details><summary><span class="st">On Your Own Computer<span class="sub">No Claude needed</span></span></summary>
        <ol class="note">
          <li>Download the <a id="repoZip" target="_blank" rel="noopener">BingoGenerator project</a> (Code → Download ZIP) and unzip it.</li>
          <li>Install Python 3.9+ and Google Chrome.</li>
          <li>In a terminal in that folder, run:<code class="cmd" id="cmdEx"></code></li>
        </ol>
        <h3>Where Your Files Go</h3>
        <p class="note">Into <code id="pathEx">library/christmas/generations/my-set/</code>: cards.pdf, caller_legend.pdf, caller.html and game.json. Change <code>--card-seed</code> for a new set of cards; run <code>python3 generate.py build --help</code> for every option.</p>
        <p class="note">New themes need new pictures drawn in code, which is where the Claude route is much faster.</p>
      </details>
    </div>
    <div class="panel about">
      <h2 style="margin-top:0">About These Games</h2>
      <p class="note src" id="source"></p>
      <p class="note"><a class="btn" id="tourLink" href="https://bh-automates.github.io/BingoGenerator/tour.html" target="_blank" rel="noopener" style="width:auto">{{i:external}}How It Works</a></p>
      <p class="note">A quick tour: open, scan, hold, and every way to play.</p>
      <div id="openWrap" hidden>
        <h2>Load Another Set</h2>
        <p class="note">Have a set that isn’t listed? Load its <b>game.json</b>: yours, or one someone shared.</p>
        <button class="btn" id="openBtn" type="button">{{i:upload}}Open Game File…</button>
        <input type="file" id="file" accept=".json,application/json" hidden>
        <p class="ferr" id="fileErr" role="alert" hidden></p>
      </div>
      <h2>Seeing an Old Version?</h2>
      <p class="note">This page keeps an offline copy so it works without internet. <b>Get Latest Version</b> drops that copy and reloads; your settings and saved games stay.</p>
      <div class="pl-btns"><button class="btn" id="freshBtn" type="button">{{i:restart}}Get Latest Version</button><button class="btn" id="wipeBtn" type="button" aria-label="Reset This Device">{{i:x}}<span class="rl"><span class="ra">Reset This Device</span><span class="rb">Tap Again to Reset</span></span></button></div>
      <p class="note"><b>Reset This Device</b> also clears what this browser remembers: theme, voice, Win With, settings and saved games. It takes two taps.</p>
      <h2>Tips</h2>
      <ul class="note tips">
        <li><b>Space</b> (or <b>N</b>) calls the next picture. Press <b>?</b> for every keyboard shortcut.</li>
        <li><b>F</b> or the Full Screen button fills the screen for a TV or projector; <b>Esc</b> leaves it.</li>
        <li>On the Master tab, click a picture (or tap it, then <b>Mark</b>) to mark it by hand.</li>
        <li><b>New Game</b> needs two taps, or press <b>Q</b> twice. On a phone, hold <b>Undo</b> for 3 seconds.</li>
        <li>Pick one or more patterns under <b>Controls → Game Settings → Win With</b>. The Winners tab shows who won first.</li>
      </ul>
      <button class="btn" id="infoClose" type="button">Done</button>
    </div>
  </div>
</section>
</div>
<script>
{
__QR__
const DATA = __DATA__;
const IC = __ICONS__;
const ic = n => '<svg class="i" viewBox="0 0 24 24" aria-hidden="true">' + IC[n] + '</svg>';
const $ = id => document.getElementById(id);
const WINS = __WINS__;   // the win patterns, one row each (WIN_PATTERNS in caller.py)
const VIEWS = ['board', 'called', 'cards', 'wins'];   // the tabs, in the order ` steps through them

// Everything this browser remembers: ONE table, one row per saved thing.
//   name: [storage key, value when nothing is saved, test a saved value must pass]
// A key that ends in ':' is followed by a set or theme id (the "tail" in store.get/set/del).
// With no test, a saved value must be the same kind as the row's default (on/off, number, text,
// list or record). A value that fails - damaged, or left there by something else - reads as the
// default, so bad saved data can never stop the page, and the next save puts a good one over it.
// Old data must keep loading: never rename a key, and keep older shapes passing their test.
const kind = v => v === null ? 'null' : Array.isArray(v) ? 'list' : typeof v;
// a record whose named fields, where it has them, are each of the kind given
const rec = fields => v => kind(v) === 'object' && Object.keys(fields).every(f => v[f] === undefined || kind(v[f]) === fields[f]);
const isText = v => typeof v === 'string';
const GAME_REC = rec({called: 'list', scene: 'number', round: 'number', at: 'number'});
const SAVED = {
  game:       ['bingo-caller:', {}, v => Array.isArray(v) || GAME_REC(v)],   // + KEY(): the calls so far (a bare list is the oldest format)
  gamePrev:   ['bingo-caller:', null, GAME_REC],                               // + KEY():prev: an old game set aside, for Restore
  last:       ['bingo-caller:last', null, isText],                             // the set to reopen
  themeSet:   ['bingo-caller:themeSet:', null, isText],                        // + theme: the set last used in that theme
  voiceV1:    ['bingo-caller:voice', {}, rec({rate: 'number', gap: 'number'})],     // two older versions' voice settings: only their
  voiceV2:    ['bingo-caller:voice2', {}, rec({rate: 'number', gap: 'number'})],    //   speed and pause are read; never written
  voice:      ['bingo-caller:voice3', {}, rec({voice: 'string', rate: 'number', gap: 'number'})],
  view:       ['bingo-caller:stageView', VIEWS[0], v => VIEWS.includes(v)],     // first run: tab 1 (Master), so a new caller sees the game
  viewShown:  ['bingo-caller:stageShow', true],
  bingoPop:   ['bingo-caller:bingoPop', false],
  dark:       ['bingo-caller:stageDark', false],
  showCount:  ['bingo-caller:stageShowCount', true],
  wins:       ['bingo-caller:wins', Object.fromEntries(WINS.filter(w => w.on).map(w => [w.id, true]))],
  chime:      ['bingo-caller:chime', true],
  facts:      ['bingo-caller:facts', true],
  collapsed:  ['bingo-caller:collapsed', {}],
  marks:      ['bingo-player:', null, v => Array.isArray(v) || rec({marks: 'list', at: 'number'})(v)],   // + set id:card number (a bare list is the oldest format)
  card:       ['bingo-player:card:', 0],      // + set id: the player's card number
  card2:      ['bingo-player:card2:', 0],     // + set id: their second card
  playerHead: ['bingo-player:head', true]
};
const store = {
  key(name, tail) { return SAVED[name][0] + (tail || ''); },
  get(name, tail) {
    const [, def, ok] = SAVED[name];
    const fresh = () => def && typeof def === 'object' ? JSON.parse(JSON.stringify(def)) : def;   // a new copy each time
    try {
      const raw = localStorage.getItem(store.key(name, tail));
      if (raw === null) return fresh();
      const v = JSON.parse(raw);
      return (ok ? ok(v) : kind(v) === kind(def)) ? v : fresh();
    } catch (e) { return fresh(); }
  },
  set(name, v, tail) { try { localStorage.setItem(store.key(name, tail), JSON.stringify(v)); } catch (e) {} },
  del(name, tail) { try { localStorage.removeItem(store.key(name, tail)); } catch (e) {} }
};
// Letter colour for SMALL text: a touch darker so it stays readable (e.g. the gold N).
const tc = L => 'color-mix(in srgb,' + G.letter_colors[L] + ' 78%, black)';
// Readable theme colours. A theme's colours are chosen for its printed cards, and some are too pale
// for text on a screen (white on Standard Bingo's gold was 1.8 to 1). deepen() leaves a colour
// alone when it already reads, and otherwise mixes in just enough black, 2% at a time, to reach
// TEXT_MIN against the colour it meets. load() turns the results into the CSS tokens
// --inner-deep and --outer-deep (under white text, or as text on white), --outer-ink (text on a
// chip) and --subtitle-ink (the subtitle on the header's pale band). Dark Mode has its own rules.
const TEXT_MIN = 4.5;                                     // contrast for normal text (WCAG AA)
const WHITE = [255, 255, 255], CHIP = [241, 239, 234];    // CHIP: the pale chips text sits on (--chip)
const hexRgb = h => /^#[0-9a-f]{6}$/i.test(h || '') ? [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)) : null;
const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
const contrast = (a, b) => (Math.max(lum(a), lum(b)) + 0.05) / (Math.min(lum(a), lum(b)) + 0.05);
function deepen(hex, meets) {
  const c = hexRgb(hex);
  if (!c) return hex;                                     // not #RRGGBB: left as it is
  let p = 100, m = c;
  while (p > 0 && contrast(m, meets) < TEXT_MIN) { p -= 2; m = c.map(v => Math.round(v * p / 100)); }
  return p === 100 ? hex : 'rgb(' + m.join(',') + ')';
}
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

let G = null, T = null, letterOf = {}, ALL = [], called = [], sceneIx = 0, timer = null, armed = null;
const KEY = () => G.id + ':' + ALL.length + ':' + G.cards.length;   // the tail of this game's rows in SAVED
let factRound = 0;   // which fun fact each picture shows; moves on with every New game
// A saved game with no calls for STALE_MS (or saved before games carried a time) is from an earlier
// party: the caller opens on a new game, and the old one waits under KEY():prev with a Restore
// button on the start screen until the first call. Player cards clear their old marks the same way.
const STALE_MS = 6 * 3600 * 1000;
const KEEP_PREV = 3;   // the old game stays restorable until the new one has this many calls (a reflex tap + Undo is no loss)
let savedAt = 0, restoreGame = null, autoPick = false;
const isOld = at => !(at > Date.now() - STALE_MS);
const save = () => {
  savedAt = Date.now();
  store.set('game', {called, scene: sceneIx, round: factRound, at: savedAt}, KEY());
  if (called.length && DATA.library) store.set('last', G.id);   // a game being played is the one to reopen
  if (called.length >= KEEP_PREV && restoreGame) { restoreGame = null; store.del('gamePrev', KEY() + ':prev'); }   // the new game is under way
};
function freshIfOld() {
  if (document.body.classList.contains('player') || !called.length || !isOld(savedAt)) return false;
  restoreGame = {called: called.slice(), scene: sceneIx, round: factRound, at: savedAt};
  store.set('gamePrev', restoreGame, KEY() + ':prev');
  stopAuto(); called = []; prevWinners = new Set();
  sceneIx = (sceneIx + 1) % Math.max(1, T.scenes.length); factRound++; save();
  return true;
}
// A tab coming back into view: if another tab or window saved this game since, take that game
// (never set it aside from this tab's stale copy); otherwise set this tab's game aside if it's old.
function recheckSaved() {
  if (!G || document.body.classList.contains('player')) return;
  if ((store.get('game', KEY()).at || 0) > savedAt) { load(G); return; }
  if (freshIfOld()) { $('toast').classList.remove('show'); setClearAsk(false); showScene(); render(false); }
}
function restoreLast() {
  if (!restoreGame) return;
  const r = restoreGame; restoreGame = null; store.del('gamePrev', KEY() + ':prev');
  called = r.called.filter(n => letterOf[n]); sceneIx = r.scene || 0; factRound = r.round || 0;
  prevWinners = new Set(); save(); showScene(); render(false);
  flash('Last Game Restored · ' + called.length + ' called');
}
function rand(n) { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; }

function showScene() {
  // the header shows the scene as a band behind the title
  const top = $('sTop');
  top.querySelectorAll('.scene').forEach(x => x.remove());
  if (T.scenes && T.scenes.length) top.insertAdjacentHTML('afterbegin', T.scenes[sceneIx % T.scenes.length].replace('class="scene"', 'class="scene sl"')
    .replace(/id="([^"]+)"/g, 'id="$1-p"').replace(/url\(#([^)]+)\)/g, 'url(#$1-p)').replace(/href="#([^"]+)"/g, 'href="#$1-p"'));   // own ids: the top bar has the same scene
}

// The pictures and header scenes for one game, in that game's art style (finish, plus the drawing
// style for themes drawn several ways). Must match art_key() in caller.py.
function artKey(g) { return (g.style ? g.style + '/' : '') + (g.finish || 'color'); }
// Pictures with ids inside (clip paths) get fresh ids every time they're read: the page holds many
// copies of one picture, and url(#id) resolves to the first, which may sit in a hidden element.
let uidSeq = 0;
function uniqueIds(svg) {
  if (typeof svg !== 'string' || svg.indexOf(' id="') < 0) return svg;
  const u = '-u' + (++uidSeq);
  return svg.replace(/ id="([^"]+)"/g, ' id="$1' + u + '"').replace(/url\(#([^)]+)\)/g, 'url(#$1' + u + ')').replace(/href="#([^"]+)"/g, 'href="#$1' + u + '"');
}
function themeArt(g) {
  const th = DATA.themes[g.theme] || {}, a = (th.art || {})[artKey(g)] || {icons: {}, scenes: {}};
  const icons = new Proxy(a.icons, {get: (o, k) => uniqueIds(o[k])});
  return {name: th.name, icons: icons, scenes: (g.scenes || []).map(n => a.scenes[n]).filter(Boolean)};
}
function load(game) {
  stopAuto();
  G = game; T = themeArt(G);
  const r = document.documentElement.style;
  r.setProperty('--outer', G.colors.frame_outer); r.setProperty('--inner', G.colors.frame_inner);
  r.setProperty('--title', G.colors.title_color); r.setProperty('--subtitle', G.colors.subtitle_color);
  const band = (hexRgb(G.colors.frame_inner) || WHITE).map(v => Math.round(v * 0.09 + 255 * 0.91));   // the header's pale band: 9% of the inner colour
  r.setProperty('--inner-deep', deepen(G.colors.frame_inner, WHITE)); r.setProperty('--outer-deep', deepen(G.colors.frame_outer, WHITE));
  r.setProperty('--outer-ink', deepen(G.colors.frame_outer, CHIP)); r.setProperty('--subtitle-ink', deepen(G.colors.subtitle_color, band));
  $('themeVal').textContent = T.name; $('setVal').textContent = G.label;
  $('cmdEx').innerHTML = ('python3 generate.py build --theme ' + G.theme + ' --cards 40 --card-seed 7 --save-as my-set').split(' ').map(w => '<span>' + esc(w) + '</span>').join(' ');
  $('pathEx').textContent = 'library/' + G.theme + '/generations/my-set/';
  letterOf = {}; G.letters.forEach(L => G.columns[L].forEach(n => letterOf[n] = L));
  ALL = Object.keys(letterOf);
  const saved = store.get('game', KEY());
  called = (Array.isArray(saved) ? saved : (saved.called || [])).filter(n => letterOf[n]);
  sceneIx = saved.scene || 0; factRound = saved.round || 0; savedAt = saved.at || 0;
  const prev = store.get('gamePrev', KEY() + ':prev');
  restoreGame = called.length < KEEP_PREV && prev && Array.isArray(prev.called) && prev.called.length ? prev : null;
  freshIfOld();
  showScene();
  if (typeof renderPlayerQr === 'function') renderPlayerQr();
  $('factsLine').hidden = !(G.facts && Object.keys(G.facts).length);   // only for themes that have facts
  prevWinners = new Set();
  if (!autoPick) {   // remember the choice (this month's automatic game waits for a choice or a call)
    store.set('last', G.id);
    if (G.theme) store.set('themeSet', G.id, G.theme);
  }
  renderPick();
  showPrint();
  render(false);
}

// Print links: next to the page when it sits inside the repo (GitHub Pages, a
// downloaded copy); otherwise (shared link, artifact) the file on GitHub.
function fileHref(path) {
  const src = DATA.source || {}, host = location.hostname || '';
  const inRepo = location.protocol === 'file:' || host.endsWith('github.io') || host === 'localhost' || host === '127.0.0.1';
  if (inRepo || !src.repo) {
    const dir = (DATA.page_dir || '').split('/').filter(Boolean);
    return '../'.repeat(dir.length) + path;
  }
  return src.repo + '/raw/main/' + path.split('/').map(encodeURIComponent).join('/');
}
function showPrint() {
  const f = G.files || {}, src = DATA.source || {}, sheets = Math.ceil(G.cards.length / 2);
  const items = [];
  if (f.cards) items.push('<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.cards)) + '">' + ic('printer') + '<span>Bingo Cards (PDF)<small>' + G.cards.length + ' cards · ' + sheets + ' sheets</small></span></a>');
  if (f.legend) items.push('<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.legend)) + '">' + ic('printer') + '<span>Caller Sheets (PDF)<small>Master sheet + calling cards</small></span></a>');
  $('noPrint').hidden = !!items.length;
  $('printBtns').innerHTML = items.join('');
  const fl = $('folderLink');
  if (f.folder && src.repo) { fl.href = src.repo + '/tree/main/' + f.folder.split('/').map(encodeURIComponent).join('/'); fl.hidden = false; }
  else fl.hidden = true;
}

// Read aloud: the letter's name, a half-second pause, then the picture's name.
// Letters are spelled the way they sound so voices don't say "capital B";
// the picture name is lowercased so it's read as normal words.
const SPOKEN = {B: 'bee', I: 'eye', N: 'en', G: 'gee', O: 'oh'};
// 4. Voice settings (remembered): which voice, speed, and the pause after the letter.
// Bingo needs a crisp, clear voice, so the list is curated:
//   * Device Default (the device's own voice) is first and the default: it always plays,
//   * RECOMMENDED voices come next, when they're on the device,
//   * novelty / character / sound-effect voices are hidden,
//   * other English voices and other languages are kept below, and streamed voices come last.
const RECOMMENDED = ['Google US English', 'Samantha', 'Tessa', 'Daniel'];
const HIDDEN = ['Albert', 'Bad News', 'Bahh', 'Bells', 'Boing', 'Bubbles', 'Cellos', 'Deranged', 'Eddy', 'Flo', 'Fred',
  'Good News', 'Grandma', 'Grandpa', 'Hysterical', 'Jester', 'Junior', 'Kathy', 'Organ', 'Pipe Organ', 'Ralph', 'Reed',
  'Rocko', 'Sandy', 'Shelley', 'Superstar', 'Trinoids', 'Whisper', 'Wobble', 'Zarvox'];
const baseName = v => v.name.replace(/\s*\(.*$/, '').trim();          // "Flo (English (US))" -> "Flo"
const recRank = v => { const i = RECOMMENDED.findIndex(r => baseName(v).toLowerCase() === r.toLowerCase()); return i < 0 ? 99 : i; };
const isHidden = v => HIDDEN.some(h => baseName(v).toLowerCase() === h.toLowerCase());
// Saved under a new key so everyone starts on Device Default again (speed and pause carry over).
const oldVs = Object.assign({}, store.get('voiceV1'), store.get('voiceV2'));
const vs = Object.assign({voice: '', rate: oldVs.rate || 0.9, gap: oldVs.gap || 0.5}, store.get('voice'));   // '' = Device Default
let voices = [];
// The list: Device Default first (the device's own voice: always plays, offline too), then the
// voices on this device, then streamed voices (Chrome's "Google …" voices come from Google's
// servers; when that fails the browser quietly plays its own voice instead, and the page can't tell).
const streamed = v => v.localService === false;
function fillVoices() {
  if (!('speechSynthesis' in window)) { $('voiceBtn').hidden = true; return; }
  const seen = new Set();
  const got = speechSynthesis.getVoices().filter(v => !isHidden(v) && !seen.has(v.voiceURI) && seen.add(v.voiceURI));
  // Phones hand the list over a bit at a time (iPhones often fire no "voiceschanged" at all), so
  // the list is read again until it settles; a refill never shrinks a list that already loaded.
  if (got.length < voices.length && $('voiceSel').options.length > 1) return;
  // Nothing new: leave the list alone, so an open dropdown isn't rebuilt under the caller's finger.
  const ids = got.map(v => v.voiceURI).join('|');
  if (ids === fillVoices.ids && $('voiceSel').options.length > 1) { voices = got; return; }
  fillVoices.ids = ids;
  voices = got;
  const opt = v => '<option value="' + esc(v.voiceURI) + '">' + esc(baseName(v)) + (v.lang ? ' (' + esc(v.lang) + ')' : '') + '</option>';
  const byName = (a, b) => a.name.localeCompare(b.name), byLang = (a, b) => a.lang.localeCompare(b.lang) || byName(a, b);
  const local = voices.filter(v => !streamed(v)), remote = voices.filter(streamed).sort(byLang);
  const rec = local.filter(v => recRank(v) < 99).sort((a, b) => recRank(a) - recRank(b));
  const en = local.filter(v => !rec.includes(v) && /^en/i.test(v.lang)).sort(byName);
  const other = local.filter(v => !rec.includes(v) && !/^en/i.test(v.lang)).sort(byLang);
  const remoteLabel = (remote.every(v => /^Google/i.test(v.name)) ? 'Google Streamed Voices' : 'Streamed Voices') + ' (not always available)';
  const group = (label, list) => list.length ? '<optgroup label="' + label + '">' + list.map(opt).join('') + '</optgroup>' : '';
  $('voiceSel').innerHTML = '<option value="">Device Default (always works)</option>' +
    group('Recommended (clear)', rec) + group('Other English voices', en) + group('Other languages', other) + group(remoteLabel, remote);
  $('voiceSel').value = voices.some(v => v.voiceURI === vs.voice) ? vs.voice : '';
  $('voiceNote').textContent = !voices.length ? 'Using the device\'s own voice' :
    local.length + ' on this device' + (remote.length ? ' · ' + remote.length + ' streamed' : '');
}
// The voice to speak with, taken from a fresh list (some browsers ignore a voice object from an older
// list). A voice that's gone falls back to Device Default.
// Device Default: the calls are English words, and Android's Chrome often marks the first voice in its
// list (any language) as the default. So it's an English voice on the device, in this order: the
// device's own English (navigator.language, e.g. en-US; en-US when the device isn't set to English),
// then any English; within each, the voice marked default first, then the recommended ones. With no
// English voice at all it's the voice the browser marks default, or none, so the browser uses its own.
const normLang = l => String(l || '').replace('_', '-').toLowerCase();
const wantLang = () => normLang([...(navigator.languages || []), navigator.language].find(l => /^en/i.test(l || '')) || 'en-US');
function deviceVoice(all) {
  const local = all.filter(x => !streamed(x)), want = wantLang();
  const best = list => list.slice().sort((a, b) => (b.default ? 1 : 0) - (a.default ? 1 : 0) || recRank(a) - recRank(b))[0];
  return best(local.filter(x => normLang(x.lang) === want)) || best(local.filter(x => normLang(x.lang).startsWith('en'))) ||
    local.find(x => x.default) || null;
}
function currentVoice() {
  const val = $('voiceSel').value, all = speechSynthesis.getVoices();
  const v = val && all.find(x => x.voiceURI === val);
  return v || deviceVoice(all);
}
function saveVoice() { store.set('voice', vs); }
$('rate').value = vs.rate; $('rateV').textContent = (+vs.rate).toFixed(2).replace(/0$/, '') + '×';
$('gap').value = vs.gap; $('gapV').textContent = (+vs.gap).toFixed(1) + ' s';
$('rate').oninput = () => { vs.rate = +$('rate').value; $('rateV').textContent = vs.rate.toFixed(2).replace(/0$/, '') + '×'; saveVoice(); };
$('gap').oninput = () => { vs.gap = +$('gap').value; $('gapV').textContent = vs.gap.toFixed(1) + ' s'; saveVoice(); };
$('voiceSel').onchange = () => { vs.voice = $('voiceSel').value; saveVoice(); };
$('voiceBtn').onclick = () => { const open = $('voice').hidden; if (open) fillVoices(); $('voice').hidden = !open; $('voiceBtn').setAttribute('aria-expanded', open); };
$('speak').addEventListener('change', () => { if (!$('speak').checked) { try { speechSynthesis.cancel(); } catch (e) {} } });   // off stops a call mid-sentence
$('voiceTest').onclick = () => { fillVoices(); const was = $('speak').checked; $('speak').checked = true; say('B', 'Bells'); $('speak').checked = was; };
if ('speechSynthesis' in window) {
  fillVoices();
  try { speechSynthesis.addEventListener('voiceschanged', fillVoices); } catch (e) { speechSynthesis.onvoiceschanged = fillVoices; }
  let tries = 0;
  const poll = setInterval(() => { fillVoices(); if (++tries >= 40) clearInterval(poll); }, 250);   // 10 seconds
  document.addEventListener('pointerdown', fillVoices, {once: true});   // iPhones load voices after the first tap
} else {
  // No speech engine at all (Android apps that show a downloaded page in their own viewer, such as
  // WebView): say so and point to a browser, rather than leave a switch that does nothing.
  $('voiceBtn').hidden = true; $('speak').checked = false; $('speak').disabled = true;
  const online = tourHref((DATA.source || {}).repo, 'https:', true).replace(/tour\.html$/, '');
  $('speakHint').innerHTML = 'Not available in this viewer. Open the file in Chrome, or use the <a href="' + online +
    '" target="_blank" rel="noopener">online caller</a>.';
}

function say(L, name) {
  if (!$('speak').checked || !('speechSynthesis' in window)) return;
  try {
    speechSynthesis.cancel();
    const a = new SpeechSynthesisUtterance(SPOKEN[L] || L.toLowerCase()),
          b = new SpeechSynthesisUtterance(name.replace(/&/g, ' and ').toLowerCase());
    const v = currentVoice();
    if (v) { a.voice = b.voice = v; a.lang = b.lang = v.lang.replace('_', '-'); }
    a.rate = vs.rate * 0.95; b.rate = vs.rate;
    let done = false;
    const second = () => { if (!done) { done = true; setTimeout(() => speechSynthesis.speak(b), vs.gap * 1000); } };
    a.onend = second; a.onerror = second;
    setTimeout(second, 1500);          // fallback if a browser never fires onend
    speechSynthesis.speak(a);
  } catch (e) {}
}

function render(announce) {
  const last = called[called.length - 1];
  if (last && announce) {
    say(letterOf[last], last);
    $('live').textContent = letterOf[last] + ', ' + last + '. ' + called.length + ' of ' + ALL.length + ' called.';
  }
  document.title = last ? letterOf[last] + ' · ' + last + ' — ' + G.title + ' ' + G.subtitle : G.title + ' ' + G.subtitle + ' — Caller';
  $('sUndo').disabled = $('undo').disabled = !called.length;
  updateWinners(announce);
  renderStage();
}
// Mark or unmark a picture by hand (Master tab).
function toggleCall(n) { called.includes(n) ? called.splice(called.indexOf(n), 1) : called.push(n); save(); render(false); }

function next() {
  const left = ALL.filter(n => !called.includes(n));
  if (!left.length) { stopAuto(); return; }
  called.push(left[rand(left.length)]); save(); render(true);
}
// Auto-call runs only while "Auto-call" is ticked AND Pause is off.
// Each call schedules the next, so the countdown knows exactly when it's due.
let paused = false, nextAt = 0, period = 0;
function runTimer() {
  clearTimeout(timer); timer = null; nextAt = 0;
  if ($('auto').checked && !paused) {
    period = $('secs').value * 1000; nextAt = Date.now() + period;
    timer = setTimeout(() => { next(); if (called.length < ALL.length) runTimer(); else stopAuto(); }, period);
  }
  drawCountdown(); updateWakeLock();
}
const SHORT_LAND = matchMedia('(orientation:landscape) and (max-height:520px)');
const TINY_LAND = matchMedia('(orientation:landscape) and (max-height:520px) and (max-width:600px)');
SHORT_LAND.addEventListener('change', () => drawCountdown()); TINY_LAND.addEventListener('change', () => drawCountdown());
function drawCountdown() {
  const on = $('auto').checked;
  ['sCd'].forEach(id => {
    const el = $(id); el.hidden = !on; if (!on) return;
    el.classList.toggle('paused', paused);
    const left = nextAt ? Math.max(0, nextAt - Date.now()) : 0;
    el.querySelector('.fill').style.width = paused ? '100%' : (100 - left / period * 100) + '%';
    const short = SHORT_LAND.matches;   // a phone on its side: the words sit under the bar, so keep them short
    const tiny = short && TINY_LAND.matches && $('stage').classList.contains('status-on');   // the smallest phones: just the seconds under the bar
    el.querySelector('.cdText').textContent = paused ? (short ? 'Paused' : 'Auto-Call Paused') : (tiny ? '' : short ? 'Next in ' : 'Next call in ') + Math.ceil(left / 1000) + 's';
  });
  $('sPause').hidden = !on; $('sNext').classList.toggle('autoon', on);
  if (on && !paused && nextAt) requestAnimationFrame(drawCountdown);
}
function setPaused(p) {
  paused = p;
  ['sPause'].forEach(id => { $(id).classList.toggle('on', p); $(id).setAttribute('aria-pressed', p); $(id).innerHTML = ic(p ? 'play' : 'pause');
    $(id).setAttribute('aria-label', p ? 'Resume Auto-Call' : 'Pause Auto-Call'); });
  runTimer();
}
// Keep the screen awake while presenting or auto-calling: browsers pause a page once the
// screen goes dark, so calls can't continue with the screen off.
let wakeLock = null;
async function updateWakeLock() {
  const want = !!document.fullscreenElement || ($('auto').checked && !paused) || document.body.classList.contains('player');
  try {
    if (want && !wakeLock && document.visibilityState === 'visible' && navigator.wakeLock) {
      wakeLock = await navigator.wakeLock.request('screen');
      wakeLock.addEventListener('release', () => { wakeLock = null; });
    } else if (!want && wakeLock) { const w = wakeLock; wakeLock = null; await w.release(); }
  } catch (e) { wakeLock = null; }
}
let lastVisChange = 0;
document.addEventListener('visibilitychange', () => {
  lastVisChange = Date.now();
  if (document.visibilityState === 'visible') recheckSaved();
  if (document.visibilityState === 'visible' && PL && playerFreshIfOld()) renderPlayer(false);
  if (document.visibilityState === 'visible') { updateWakeLock(); if ($('auto').checked && !paused && nextAt && Date.now() >= nextAt) runTimer(); }
});
function stopAuto() { $('auto').checked = false; runTimer(); }
$('sPause').onclick = () => setPaused(!paused);
$('auto').onchange = () => { if ($('auto').checked && !paused) next(); runTimer(); };
function showSecs() {
  const v = $('secs').value;
  $('secsv').textContent = v + 's';
  $('secsChip').firstChild.textContent = 'Every ' + v + 's';
  $('qsecs').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === String(v)));
}
$('secs').oninput = () => { showSecs(); runTimer(); };
$('secsChip').onclick = () => { const open = $('secsPick').hidden; $('secsPick').hidden = !open; $('secsChip').setAttribute('aria-expanded', open); };
$('qsecs').onclick = e => { const b = e.target.closest('button[data-s]'); if (!b) return; $('secs').value = b.dataset.s; showSecs(); runTimer(); };
showSecs();
function undo() { if (!called.length) return; called.pop(); save(); render(false); hideSnack(); }
$('undo').onclick = $('sUndo').onclick = undo;
// Hold Undo for 3 seconds: the "Clear the Boards?" prompt (New Game). Phones have no Q key, and
// New Game sits at the bottom of Controls. The button fills with red while you hold, and a short
// note says to keep holding. Letting go early is a normal Undo; a finished hold doesn't also undo.
// It still needs the Clear Boards tap, so it stays a two-step action.
const HOLD_MS = 3000;
let holdT = 0, holdHintT = 0, held = false;
function holdStart(e) {
  if ($('sUndo').disabled || e.button > 0) return false;
  held = false; clearTimeout(holdT); clearTimeout(holdHintT);
  $('sUndo').classList.add('holding');
  holdHintT = setTimeout(() => flash(called.length === ALL.length ? 'Hold for Reset…' : 'Hold for New Game…'), 500);
  holdT = setTimeout(() => {
    held = true; holdEnd(); hideSnack(); setClearAsk(true);
    try { if (navigator.vibrate) navigator.vibrate(30); } catch (err) {}
  }, HOLD_MS);
  return true;
}
function holdEnd() { clearTimeout(holdT); clearTimeout(holdHintT); $('sUndo').classList.remove('holding'); }
// Mouse and pen: pointer events, and the click that follows undoes (unless the hold finished).
$('sUndo').addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') { held = false; holdStart(e); } });
['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => $('sUndo').addEventListener(ev, e => { if (e.pointerType !== 'touch') holdEnd(); }));
$('sUndo').addEventListener('contextmenu', e => e.preventDefault());   // no long-press menu on phones
$('sUndo').onclick = () => { if (held) { held = false; return; } undo(); };
// Touch: phones treat a long press as "select text" or "open a menu" and cancel the pointer, so the
// hold never finished. Taking the touch (preventDefault on touchstart) stops that; it also stops the
// click, so a short tap undoes on touchend. Sliding off the button cancels without undoing.
let touchHold = false;
$('sUndo').addEventListener('touchstart', e => {
  if ($('sUndo').disabled) return;
  e.preventDefault(); touchHold = holdStart({});
}, {passive: false});
$('sUndo').addEventListener('touchmove', e => {
  if (!touchHold) return;
  const p = e.touches[0], r = $('sUndo').getBoundingClientRect();
  if (p && (p.clientX < r.left || p.clientX > r.right || p.clientY < r.top || p.clientY > r.bottom)) { touchHold = false; holdEnd(); }
}, {passive: true});
$('sUndo').addEventListener('touchend', e => {
  e.preventDefault();
  if (!touchHold) { held = false; return; }
  touchHold = false; holdEnd();
  if (held) held = false; else undo();
});
$('sUndo').addEventListener('touchcancel', () => { touchHold = false; holdEnd(); });
// Hold Call Next for 3 seconds: Auto-Call on (it calls straight away, as the switch does), or off
// if it's already running. A tap is a normal call; a finished hold doesn't also call. Same touch
// handling as Undo, so phones don't start a text selection mid-hold.
let nHoldT = 0, nHintT = 0, nHeld = false, nTouch = false;
function nextHoldStart(e) {
  if ($('sNext').disabled || e.button > 0) return false;
  nHeld = false; clearTimeout(nHoldT); clearTimeout(nHintT);
  $('sNext').classList.add('holding');
  const on = $('auto').checked;
  nHintT = setTimeout(() => flash(on ? 'Hold to Stop Auto-Call…' : 'Hold for Auto-Call…'), 500);
  nHoldT = setTimeout(() => {
    nHeld = true; nextHoldEnd();
    if (!on && paused) setPaused(false);
    $('auto').checked = !on; $('auto').dispatchEvent(new Event('change'));
    flash(on ? 'Auto-Call Off' : 'Auto-Call On · ' + $('secs').value + 's');
    try { if (navigator.vibrate) navigator.vibrate(30); } catch (err) {}
  }, HOLD_MS);
  return true;
}
function nextHoldEnd() { clearTimeout(nHoldT); clearTimeout(nHintT); $('sNext').classList.remove('holding'); }
// A hold that ended off the button leaves no click to clear nHeld, so each new press clears it.
$('sNext').addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') { nHeld = false; nextHoldStart(e); } });
$('sNext').addEventListener('keydown', e => { if (e.key === 'Enter' && e.repeat) e.preventDefault(); });   // holding Enter calls once
['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => $('sNext').addEventListener(ev, e => { if (e.pointerType !== 'touch') nextHoldEnd(); }));
$('sNext').addEventListener('contextmenu', e => e.preventDefault());
$('sNext').addEventListener('touchstart', e => { if ($('sNext').disabled) return; e.preventDefault(); nTouch = nextHoldStart({}); }, {passive: false});
$('sNext').addEventListener('touchmove', e => {
  if (!nTouch) return;
  const p = e.touches[0], r = $('sNext').getBoundingClientRect();
  if (p && (p.clientX < r.left || p.clientX > r.right || p.clientY < r.top || p.clientY > r.bottom)) { nTouch = false; nextHoldEnd(); }
}, {passive: true});
$('sNext').addEventListener('touchend', e => {
  e.preventDefault();
  if (!nTouch) { nHeld = false; return; }
  nTouch = false; nextHoldEnd();
  if (nHeld) nHeld = false; else next();
});
$('sNext').addEventListener('touchcancel', () => { nTouch = false; nextHoldEnd(); });
// Z works the same way: a press undoes when you let go; holding Z 3 seconds opens the prompt.
// Key repeat is ignored, so holding Z never undoes call after call.
let zDown = false;
function zRelease(cancel) {
  if (!zDown) return; zDown = false; holdEnd();
  if (held) held = false; else if (!cancel) undo();
}
document.addEventListener('keyup', e => { if (e.key === 'z' || e.key === 'Z') zRelease(false); });
window.addEventListener('blur', () => zRelease(true));   // switched away mid-hold: no undo
// 2. "Called B Bells" note for a few seconds after each call (Undo is a button next to Pause)
let snackTimer = null;
function snack(html) { $('snackText').innerHTML = html; $('snack').classList.add('show'); clearTimeout(snackTimer); snackTimer = setTimeout(hideSnack, 4500); }
function hideSnack() { $('snack').classList.remove('show'); }
$('reset').onclick = () => {      // two taps: pop-up confirm dialogs are blocked in some viewers
  // Both labels sit in the same spot (the wider one sets the width), so the button never moves.
  const arm = on => { $('reset').classList.toggle('armed', on); $('reset').setAttribute('aria-label', on ? 'Clear Boards? Tap again to confirm' : 'New Game'); };
  if (!armed) { arm(true); armed = setTimeout(() => { armed = null; arm(false); }, 3000); return; }
  clearTimeout(armed); armed = null; arm(false);
  newGame();
};
function newGame() {
  setClearAsk(false);
  stopAuto(); called = []; prevWinners = new Set(); $('toast').classList.remove('show');
  sceneIx = (sceneIx + 1) % Math.max(1, T.scenes.length); factRound++; save(); showScene();
  render(false);
  if (!$('stage').hidden) { setDrawer(false); renderStage(); $('sNext').focus(); }
}
// Q asks first; Q again (or Clear Boards) clears. x, Cancel or Esc closes.
function setClearAsk(open) { $('clearAsk').hidden = !open; if (open) $('clearAskGo').focus(); }
$('clearAskGo').onclick = newGame;
$('sNow').addEventListener('click', e => { if (e.target.closest('#sRestore')) restoreLast(); });   // Restore on the start screen
$('clearAskX').onclick = $('clearAskNo').onclick = () => setClearAsk(false);
$('clearAsk').onclick = e => { if (e.target === $('clearAsk')) setClearAsk(false); };
// 3. Keyboard shortcuts (ignored while typing in a field or with Ctrl/Cmd/Alt held).
function flipSwitch(id, name) {
  const el = $(id); el.checked = !el.checked; el.dispatchEvent(new Event('change'));
  flash(name + (el.checked ? ' On' : ' Off'));
}
// A short see-through note for keyboard toggles ("Dark Mode On"), so a key press never goes unseen.
function flash(text) { $('snackText').textContent = text; $('snack').classList.add('show'); clearTimeout(snackTimer); snackTimer = setTimeout(hideSnack, 1800); }
function setHelp(open) { $('help').hidden = !open; if (open) $('helpX').focus(); }
$('sHelp').onclick = () => setHelp(true);
$('helpX').onclick = () => setHelp(false);
$('help').onclick = e => { if (e.target === $('help')) setHelp(false); };
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey || document.body.classList.contains('player')) return;   // no caller shortcuts on a player's card
  const tag = e.target.tagName;
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(tag)) return;
  const k = e.key;
  if (e.defaultPrevented && k !== 'Escape') return;   // a button or tile already used this key
  // Behind Game Setup nothing is called or undone (you couldn't see it happen): calling keys, Auto-Call
  // (it calls straight away), New Game and the tabs wait. Settings and menus still work.
  if (!$('info').hidden && !['Escape', '?', '/'].includes(k) && !'ewrsdfvbcp'.includes(k.toLowerCase())) return;
  if (k === 'Escape') { if (!$('clearAsk').hidden) { setClearAsk(false); e.preventDefault(); } else if (!$('help').hidden) { setHelp(false); e.preventDefault(); } return; }
  if (!$('clearAsk').hidden) { if (k === 'q' || k === 'Q') { e.preventDefault(); newGame(); } return; }
  if (!$('help').hidden && k !== '?' && k !== '/') return;
  if (!$('sCard').hidden && $('sCard').classList.contains('bingo')) return;   // the bingo moment: Back to Calling first
  const lk = k.length === 1 ? k.toLowerCase() : k;   // shortcuts sit under the left hand
  // Space always calls, even when a top-bar or tab button still has focus (closing Controls or Game
  // Setup hands focus back to its button, and Space would press it again). Only a button inside an
  // open menu or pop-up keeps Space, so keyboard users can still press those.
  const inMenu = tag === 'BUTTON' && e.target.closest('#sDrawer, #info, #help, #sCard, #qrBig, #clearAsk');
  if ((k === ' ' && !inMenu) || lk === 'n') { e.preventDefault(); if (!e.repeat) next(); }   // holding the key calls once
  else if (k === 'z' || k === 'Z') { e.preventDefault(); if (!e.repeat && !zDown) zDown = holdStart({}); }
  else if (k === 'q' || k === 'Q') { e.preventDefault(); setClearAsk(true); }
  else if (lk === 'x') { if ($('auto').checked) { e.preventDefault(); setPaused(!paused); flash(paused ? 'Auto-Call Paused' : 'Auto-Call Resumed'); } }
  else if (lk === 'e') { e.preventDefault(); setInfo($('info').hidden); }
  else if ('1234'.includes(k) && k.length === 1) { e.preventDefault(); pickView(['board', 'called', 'cards', 'wins'][+k - 1]); }
  else if (k === '5') { e.preventDefault(); $('sEye').click(); }
  else if (k === '`' || k === '~') { e.preventDefault(); cycleView(); }
  else if (lk === 'r') { if (playerLink()) { e.preventDefault(); showQrBig($('qrBig').hidden); } }
  else if (lk === 's') { e.preventDefault(); flipSwitch('showFacts', 'Fun Facts'); }
  else if (lk === 'a') { e.preventDefault(); flipSwitch('auto', 'Auto-Call'); }
  else if (lk === 'v') { e.preventDefault(); if ($('speak').disabled) flash('Read Aloud isn’t available in this viewer'); else flipSwitch('speak', 'Read Calls Aloud'); }
  else if (lk === 'b') { e.preventDefault(); flipSwitch('sShowCount', 'Show Bingo Count'); }
  else if (lk === 'c') { e.preventDefault(); flipSwitch('chime', 'Chime on Bingo'); }
  else if (lk === 'p') { e.preventDefault(); flipSwitch('sBingoPop', 'Bingo Pop-Up'); }
  else if (lk === 'd') { e.preventDefault(); flipSwitch('sDark', 'Dark Mode'); }
  else if (lk === 'w') { e.preventDefault(); setDrawer($('sDrawer').hidden); if (!$('sDrawer').hidden) $('sDrawerX').focus(); else $('sCtl').focus(); }
  else if (k === '?' || k === '/') { e.preventDefault(); setHelp($('help').hidden); }   // / is ? without Shift
});

// Presenter mode: a full-screen view for a TV or projector (F toggles, Esc exits).
// Each picture has several fun facts; every round (New game) shows the next one.
function factFor(name) {
  const f = G && G.facts && G.facts[name]; if (!f) return '';
  const list = Array.isArray(f) ? f : [f];
  return list[factRound % list.length];
}
// Fun fact: a fixed two-line box under the name, so the picture never changes size. A long fact
// shrinks until it fits two lines; a short one sits centered in the box.
// The picture name stays on one line: a long name ("Star of Bethlehem" on a phone) shrinks to fit.
function fitName() {
  const el = $('sNow').querySelector('.s-call'); if (!el) return;
  el.style.fontSize = ''; el.style.height = '';
  el.style.height = el.offsetHeight + 'px';   // keep the full-size line height when the text shrinks
  let fs = parseFloat(getComputedStyle(el).fontSize);
  while (el.scrollWidth > el.clientWidth + 1 && fs > 16) { fs -= 1; el.style.fontSize = fs + 'px'; }
}
// Phone on its side: the title, subtitle and pills share one row beside the buttons. When they don't
// fit (a small phone, a long title), the title and subtitle shrink together. It fits against the widest
// pills the game can show ("40 / 40 called", the bingo pill), so the title never changes size mid-game.
function fitTop() {
  const w = document.querySelector('.stage .s-top .words'), h = document.querySelector('.stage .s-top h1'), sp = document.querySelector('.stage .s-top .ttl span');
  if (!w || !h) return;
  h.style.fontSize = ''; if (sp) sp.style.fontSize = '';
  if (!SHORT_LAND.matches) return;
  const tools = document.querySelector('.stage .s-tools');   // the row stops where the buttons start
  if (tools) document.querySelector('.stage .s-top').style.setProperty('--toolsw', tools.offsetWidth + 'px');
  const pills = $('sCountTop'), was = pills.innerHTML;
  if (G) pills.innerHTML = '<span class="pill"><span class="pt">' + ALL.length + ' / ' + ALL.length + ' called</span></span><span class="pill red">' + ic('trophy') + '<span class="pt">' + G.cards.length + ' bingos</span></span>';
  const room = () => (tools ? tools.getBoundingClientRect().left : w.getBoundingClientRect().right) - 8;
  const end = () => Math.max(...[...w.querySelectorAll('.ttl > *, .s-hcount > *')].map(e => e.getBoundingClientRect().right));
  let f = parseFloat(getComputedStyle(h).fontSize); const r = sp ? parseFloat(getComputedStyle(sp).fontSize) / f : 0;
  while (end() > room() && f > 14) { f -= 1; h.style.fontSize = f + 'px'; if (sp) sp.style.fontSize = (f * r).toFixed(1) + 'px'; }
  pills.innerHTML = was;
}
function fitFact() {
  const box = $('sNow').querySelector('.s-fact'), sp = box && box.firstChild; if (!sp) return;
  sp.style.fontSize = '';
  let fs = parseFloat(getComputedStyle(sp).fontSize);
  while (sp.offsetHeight > box.clientHeight + 1 && fs > 9) { fs -= 0.5; sp.style.fontSize = fs + 'px'; }
}
// The picture takes the height the name and the fun-fact box leave. On a short screen (a phone on
// its side with the browser bar showing) it shrinks, so the name and fact never run into Call Next.
// Its size depends only on the screen (the name and fact boxes are fixed heights), so it doesn't
// change from call to call.
function fitHalo() {
  const now = $('sNow'), halo = now.querySelector('.s-halo'); if (!halo) return;
  halo.style.width = halo.style.height = '';
  const cs = getComputedStyle(now);
  const room = now.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
  let rest = 0;
  for (const el of now.children) if (el !== halo) { const m = getComputedStyle(el); rest += el.offsetHeight + parseFloat(m.marginTop) + parseFloat(m.marginBottom); }
  const fit = Math.floor(room - rest), r = $('sRecent');
  r.style.removeProperty('--pv'); r.dataset.fitpv = '';
  if (fit < halo.offsetHeight) {
    const size = Math.max(60, fit);
    halo.style.width = halo.style.height = size + 'px';
    // the recent-calls column beside it shrinks to match, so it stays centred on the picture
    if (matchMedia('(orientation:landscape)').matches) {
      const gap = parseFloat(getComputedStyle(r).rowGap) || 0, pv = Math.floor((size - 3 * gap) / 4);
      if (r.firstElementChild && r.firstElementChild.offsetHeight > pv) { r.style.setProperty('--pv', pv + 'px'); r.dataset.fitpv = pv; }
    }
  }
}
// Landscape: the recent-calls column is centred on the big picture's circle (the picture sits above
// the name and fact, so it isn't the middle of its row).
// Panel hidden: the eye lines up under the last top-bar button (Full Screen, or Controls where full
// screen isn't possible), right edges matching and the same size, a small gap below the header line.
function placeEye() {
  const side = document.querySelector('#stage .s-side'), eye = $('sEye');
  side.style.top = side.style.right = ''; eye.style.width = eye.style.height = '';
  if (sShow) return;
  const anchor = [$('sFull'), $('sCtl')].find(b => b.offsetWidth), st = $('stage').getBoundingClientRect();
  if (!anchor) return;
  const a = anchor.getBoundingClientRect(), small = innerWidth <= 600 || innerHeight <= 520;
  side.style.right = Math.round(st.right - a.right) + 'px';
  side.style.top = Math.round($('sTop').getBoundingClientRect().bottom - st.top + (small ? 10 : 16)) + 'px';
  eye.style.width = eye.style.height = Math.round(Math.min(a.height, 48)) + 'px';
}
function placeRecent() {
  placeEye();
  const r = $('sRecent'), halo = $('sNow').querySelector('.s-halo'), land = matchMedia('(orientation:landscape)').matches;
  r.style.marginTop = r.style.marginLeft = '';
  const call0 = $('sNow').querySelector('.s-call');
  if (call0 && call0.style.maxWidth) { call0.style.maxWidth = ''; fitName(); }
  if (!halo || !r.offsetHeight || !land) return;
  // tabs panel hidden in landscape: the call is centred, so the column sits just right of the picture
  if (land && !sShow) { const h0 = halo.getBoundingClientRect(), b0 = r.getBoundingClientRect(); r.style.marginLeft = Math.max(0, h0.right + 14 - b0.left) + 'px'; }
  if (innerHeight <= 520 && sizeRecentTall(r, halo)) return;
  const h = halo.getBoundingClientRect(), b = r.getBoundingClientRect();
  r.style.marginTop = Math.max(0, h.top + h.height / 2 - b.top - b.height / 2) + 'px';
}
// Short landscape (a phone on its side): the recent-calls column may run from the top of the picture
// down to the bottom of the called name instead of staying centred on the picture, so each chip's
// picture can be at least twice its letter badge. Its size depends only on the screen (the picture's
// size), never on the called name, so the chips don't move from call to call; instead the name line is
// kept clear of the column (a long name shrinks, as fitName() does anyway). Returns false (keep the
// centred column) when the picture alone already gives chips that size.
function sizeRecentTall(r, halo) {
  const call = $('sNow').querySelector('.s-call'), first = r.firstElementChild; if (!call || !first) return false;
  if (r.dataset.fitpv) r.style.setProperty('--pv', r.dataset.fitpv + 'px'); else r.style.removeProperty('--pv');   // start from fitHalo's size
  const gap = parseFloat(getComputedStyle(r).rowGap) || 0, badge = first.querySelector('b'), bw = badge ? badge.offsetWidth : 14;
  const need = Math.ceil(2 * bw / 0.74);                    // chip size whose picture (74%) is 2x the badge
  if (first.offsetHeight >= need) return false;
  const h = halo.getBoundingClientRect(), c = call.getBoundingClientRect(), b = r.getBoundingClientRect();
  const span = c.bottom - h.top;
  const side = b.right - h.right - 8;                      // room right of the picture
  const pv = Math.floor(Math.min(64, (span - 3 * gap) / 4, side));
  if (pv <= first.offsetHeight) return false;
  r.style.setProperty('--pv', pv + 'px');
  const b2 = r.getBoundingClientRect();
  r.style.marginTop = Math.max(0, h.top - b2.top) + 'px';   // top of the column level with the picture's top
  // keep the name (centred under the picture) clear of the column: a long name shrinks instead
  const cx = h.left + h.width / 2, maxw = Math.floor(2 * (b2.left - 8 - cx));
  if (maxw > 0 && c.width > maxw) { call.style.maxWidth = maxw + 'px'; fitName(); }
  else if (maxw > 0) call.style.maxWidth = maxw + 'px';
  return true;
}
window.addEventListener('resize', () => { if (!$('stage').hidden) { fitTop(); fitName(); fitFact(); fitHalo(); placeRecent(); } });
// Fonts and the first layout settle after start-up: size everything again once they have.
const resettle = () => { if (!$('stage').hidden && G) renderStage(); };
window.addEventListener('load', resettle);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(resettle);
function renderStage() {
  if ($('stage').hidden) return;
  const last = called[called.length - 1];
  $('sRecent').hidden = !called.length;   // the start screen (QR code) has no recent calls
  $('sT').textContent = G.title; $('sSt').textContent = G.subtitle;
  if (last) {
    const L = letterOf[last];
    $('sNow').innerHTML = '<div class="s-halo" style="--c:' + G.letter_colors[L] + '">' + (T.icons[last] || '').replace('class="ico"', 'class="pop"') + '</div>' +
      '<div class="s-call"><b class="lb" style="background:' + G.letter_colors[L] + '">' + L + '</b><span>' + esc(last) + '</span></div>' +
      ($('showFacts').checked && G.facts && Object.keys(G.facts).length ? '<div class="s-fact"><span>' + esc(factFor(last) || '') + '</span></div>' : '');
  } else {
    // Start screen (first load and after every New Game): the theme and Game Setup on top, then the
    // two ways to play, phones (QR code, taps to Show Big) and paper (this set's PDFs), how to win,
    // and Restore when an older game is waiting. All of it goes at the first call.
    const link = playerLink(), builtIn = !/\(opened\)$/.test(G.label || '');
    const wins = WIN_IDS.filter(id => $(id).checked).map(id => $(id).closest('label').textContent.trim());
    const f = G.files || {}, sheets = Math.ceil(G.cards.length / 2), phones = !!(link && builtIn), paper = builtIn && !!(f.cards || f.legend);
    const sets = DATA.games.filter(g => g.theme === G.theme).length;
    const nm = G.set_name || (/\(opened\)$/.test(G.label || '') ? G.label : '');
    const sub = (sets > 1 && nm ? nm + ' · ' : '') + picsOf(G) + ' pictures · ' + G.cards.length + ' cards';
    const own = T.icons[(DATA.themes[G.theme] || {}).thumb_name] || themeThumb(G.theme);   // drawn like this set
    const pick = '<span class="gth">' + own + '</span><span class="sname"><b>' + esc((DATA.themes[G.theme] || {}).name || G.title) + '</b><small>' + esc(sub) + '</small></span>';
    const ways = (phones ? '<div class="s-way"><div class="s-wt">' + ic('qr') + 'On phones</div>' +
        '<button class="s-qr" id="sQrBig" type="button" aria-label="Show the QR code big" title="Show big">' + QR.svg(link) + '<span class="s-zoom">' + ic('full') + '</span></button>' +
        '<div class="s-wn">Scan for a card</div></div>' : '') +
      (paper ? '<div class="s-way"><div class="s-wt">' + ic('printer') + 'On paper</div><span class="s-pbig">' + ic('printer') + '</span>' +
        (f.cards ? '<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.cards)) + '">' + ic('printer') + '<span>Bingo Cards<i> (PDF)</i></span></a>' : '') +
        (f.legend ? '<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.legend)) + '">' + ic('printer') + '<span>Caller Sheets<i> (PDF)</i></span></a>' : '') +
        '<div class="s-wn">' + G.cards.length + ' cards · ' + sheets + ' sheets</div></div>' : '');
    $('sNow').innerHTML = '<div class="s-start' + (restoreGame ? ' has-restore' : '') + '">' +
      '<div class="s-setup">' + pick +
        '<button class="btn" id="sStartSetup" type="button" title="Game Setup (E)">' + ic('gear') + '<span>' + (DATA.library ? 'Change' : 'Game Setup') + '</span></button></div>' +
      (ways ? (phones && paper ? '<div class="s-how">How are you playing?</div>' : '') + '<div class="s-ways">' + ways + '</div>'
        : '<div class="s-wait">Get ready…</div><div class="s-startl">Cards 1–' + G.cards.length + '</div>') +
      (wins.length ? '<div class="s-startp">Win with <b>' + esc(wins.join(' · ')) + '</b></div>' : '') +
      (restoreGame ? '<div class="s-restore"><span class="rt">Started fresh · last game ' + (restoreGame.at ? esc(new Date(restoreGame.at).toLocaleDateString(undefined, {weekday: 'short', month: 'short', day: 'numeric'})) + ', ' : '') +
        restoreGame.called.length + ' called</span><button class="btn" id="sRestore" type="button">' + ic('undo') + '<span class="r1">Restore</span><span class="rx">Restore Last Game</span></button></div>' : '') + '</div>';
    $('sStartSetup').onclick = () => setInfo(true);
    if ($('sQrBig')) $('sQrBig').onclick = () => showQrBig(true);
  }
  $('sNextL').textContent = called.length ? 'Call Next' : 'Call First Picture';
  $('sNext').setAttribute('aria-label', $('sNextL').textContent + ($('auto').checked ? ', hold to stop Auto-Call' : ', hold for Auto-Call'));
  fitTop(); fitName(); fitFact(); fitHalo();
  // the 4 calls before this one, beside the big picture: tinted with the letter colour, letter in the
  // corner; always 4 slots (empty ones dashed) so nothing moves as the game starts
  const prev = called.slice(-5, -1).reverse();   // the 4 calls before this one, newest first
  $('sRecent').innerHTML = [0, 1, 2, 3].map(i => { const n = prev[i];
    return n ? '<div class="s-pv" style="--c:' + G.letter_colors[letterOf[n]] + '" title="' + letterOf[n] + ' ' + esc(n) + '"><b>' + letterOf[n] + '</b>' + (T.icons[n] || '') + '</div>'
             : '<div class="s-pv empty" aria-hidden="true"></div>'; }).join('');
  $('sNext').disabled = called.length === ALL.length;
  doneBar(called.length === ALL.length);
  placeRecent(); requestAnimationFrame(() => { fitHalo(); placeRecent(); });
  renderStageStatus();
}
// Every picture called: Undo becomes the big green "Hold for Reset" button (the primary one; a tap
// still undoes) and Call Next, which has nothing left to call, shrinks to a quiet white button.
// The two swap the primary look, so each screen size's sizing rules carry over unchanged.
function doneBar(done) {
  const u = $('sUndo'), n = $('sNext');
  document.querySelector('.stage .s-bar').classList.toggle('done', done);
  n.classList.toggle('primary', !done);
  u.classList.toggle('primary', done); u.classList.toggle('iconbtn', !done);
  u.setAttribute('aria-label', done ? 'Hold for Reset (tap to Undo Last Call)' : 'Undo Last Call (hold for New Game)');
  u.title = done ? 'Hold 3 s to Reset · tap to Undo Last Call (Z)' : 'Undo Last Call (Z) · hold 3 s to clear all';
}
// Side panel tabs (choices remembered): Master, Called, Cards, Winners.
//   Master  - the master board: names where there's room (click marks by hand), else pictures with a
//             tap tip and a Mark button. Sized to fit.
//   Called  - every call so far, newest first, with its call number.
//   Cards   - every card number; bingos in red with a star. Sized to fit, no scrollbar.
//   Winners - each card's first bingo, in order, ties flagged.
//   Eye       - show / hide the panel.
let sView = store.get('view');
let sShow = store.get('viewShown');
// Biggest square cells that fit n items in a W x H box.
function fitCells(n, W, H, gap) {
  let best = {cols: 1, size: 0};
  for (let cols = 1; cols <= n; cols++) {
    const rows = Math.ceil(n / cols);
    const size = Math.min((W - (cols - 1) * gap) / cols, (H - (rows - 1) * gap) / rows);
    if (size > best.size) best = {cols, size};
  }
  best.size = Math.floor(Math.min(best.size, 72));
  return best;
}
function renderStageStatus() {
  if ($('stage').hidden || !G) return;
  if (sCardNo) showStageCard(sCardNo, true);   // keep an open card up to date as calls come in
  const anyCond = WIN_IDS.some(id => $(id).checked), cs = new Set(called);
  // "# called · # cards have bingo" on one line
  let n = 0;
  if (anyCond) G.cards.forEach(card => { if (evalCard(card, cs).met.length) n++; });
  $('sCountTop').innerHTML = '<span class="pill"><span class="pt">' + called.length + ' / ' + ALL.length + ' called</span><span class="pbar"><span style="width:' + (called.length / ALL.length * 100) + '%"></span></span></span>' +
    (anyCond && $('sShowCount').checked ? '<span class="pill' + (n ? ' red' : '') + '">' + (n ? ic('trophy') + '<span class="pt">' + n + (n === 1 ? ' bingo' : ' bingos') + '</span>' : '<span class="pt">No bingos yet</span>') + '</span>' : '');
  [['sViewCards', 'cards'], ['sViewWins', 'wins'], ['sViewBoard', 'board'], ['sViewCalled', 'called']].forEach(([id, v]) => $(id).setAttribute('aria-pressed', sShow && sView === v));
  $('sEye').setAttribute('aria-pressed', sShow); $('sEye').innerHTML = ic(sShow ? 'eye' : 'eye-off');
  $('sEye').setAttribute('aria-label', sShow ? 'Hide this panel' : 'Show this panel');
  const box = $('sStatus');
  $('stage').classList.toggle('status-on', sShow);
  $('stage').classList.toggle('view-board', sShow && sView === 'board');
  if (!(sShow && sView === 'board')) $('stage').classList.remove('wide-board', 'wider-board');
  box.hidden = !sShow; if (!sShow) return;
  box.classList.toggle('scroll', sView === 'wins' || sView === 'called');
  const W = box.clientWidth, H = box.clientHeight, gap = 5;
  if (sView === 'cards') {
    const cline = anyCond ? '<p class="s-cgc">' + (n ? n + (n === 1 ? ' card has' : ' cards have') + ' bingo <span class="star"></span>' : 'No bingos yet') + ' · tap a card to see its map</p>' : '';
    const f = fitCells(G.cards.length, W, H - (cline ? 28 : 0), gap);
    if (f.size < 22) { f.size = 22; f.cols = Math.max(1, Math.floor((W + gap) / (22 + gap))); box.classList.add('scroll'); }   // tiny screens: readable + scroll
    box.innerHTML = cline + '<div class="s-cg" style="grid-template-columns:repeat(' + f.cols + ',' + f.size + 'px)">' +
      G.cards.map((card, i) => {
        const win = anyCond && evalCard(card, cs).met.length > 0;
        return '<div role="button" tabindex="0" data-no="' + (i + 1) + '" aria-label="Card ' + (i + 1) + '" class="' + (win ? 'win' : '') + '" style="height:' + f.size + 'px;font-size:' + Math.max(11, Math.round(f.size * 0.36)) + 'px">' + (i + 1) + '</div>';
      }).join('') + '</div>' + (anyCond ? '' : '<p class="s-note">No win condition ticked</p>');
  } else if (sView === 'called') {
    box.innerHTML = called.length
      ? '<p class="s-cgc">Newest first · ' + called.length + ' of ' + ALL.length + ' called</p><div class="s-cl">' + called.map((nm, i) => [nm, i]).reverse().map(([nm, i]) =>
          '<span' + (G.labels === false ? ' class="in"' : '') + ' style="--c:' + G.letter_colors[letterOf[nm]] + '" title="' + esc(letterOf[nm] + ' ' + nm) + '"><b>' + letterOf[nm] + '</b>' + (T.icons[nm] || '') +
          (G.labels === false ? '' : esc(nm)) + '<small>#' + (i + 1) + '</small></span>').join('') + '</div>'
      : '<p class="s-note">Nothing called yet</p>';
  } else if (sView === 'board') {
    // Room for names (laptops, TVs): tiles show the picture with its name, and a click marks or
    // unmarks it by hand. Otherwise pictures only; a tap shows the name with a Mark button.
    {
      const k0 = Math.max(...G.letters.map(L => G.columns[L].length)), gw = (W - 16) / 5, th = Math.floor(Math.min((H - 34 - 4 - (k0 - 1) * 4) / k0, 96));
      if (gw >= 88 && th >= 58) {
        $('stage').classList.remove('wide-board', 'wider-board');
        let h = '<div class="s-mb named' + (G.labels === false ? ' nolabels' : '') + '" style="grid-template-columns:repeat(5,minmax(0,1fr));grid-template-rows:34px">' +
          G.letters.map(L => '<div class="h" style="background:' + G.letter_colors[L] + '">' + L + '</div>').join('');
        for (let r = 0; r < k0; r++) G.letters.forEach(L => { const name = G.columns[L][r];
          h += name ? '<div class="t' + (cs.has(name) ? ' on' : '') + (name === called[called.length - 1] ? ' last' : '') + '" role="button" tabindex="0" style="--c:' + G.letter_colors[L] + ';height:' + th + 'px" data-l="' + L + '" data-name="' + esc(name) + '" aria-pressed="' + cs.has(name) + '">' +
            (T.icons[name] || '') + (G.labels === false ? '' : '<span class="nm">' + esc(name) + '</span>') + '</div>' : '<div style="height:' + th + 'px"></div>'; });
        box.innerHTML = h + '</div>';
        return;
      }
    }
    // Letters across the top (like the master sheet), or down the side when that gives bigger
    // pictures - e.g. a phone on its side, where height is scarce.
    const k = Math.max(...G.letters.map(L => G.columns[L].length)), g2 = 4, half = Math.ceil(k / 2), split = 14;
    // Three layouts; whichever gives the biggest pictures wins:
    //   across - B I N G O over the columns (like the master sheet)
    //   down   - letters down the left side (short, wide screens)
    //   halves - two "across" boards side by side, rows split between them (many pictures per letter)
    // `m` keeps a few px spare: real phones lose some to rounding, safe areas and borders.
    const m = 4;
    const across = Math.floor(Math.min((W - 4 * g2 - m) / 5, (H - k * g2 - m) / (k + 0.7), 72));
    const down = Math.floor(Math.min((W - k * g2 - m) / (k + 0.7), (H - 4 * g2 - m) / 5, 72));
    const halves = k >= 8 ? Math.floor(Math.min((W - 8 * g2 - split - m) / 10, (H - half * g2 - m) / (half + 0.7), 72)) : 0;
    // Near ties go to halves (two compact boards): a long sideways row only wins when its pictures
    // are clearly bigger, so a pixel either way doesn't flip the layout between window sizes.
    const best = Math.max(across, down);
    let size = halves && halves >= best - 2 ? halves : best;
    let mode = size === halves && halves >= best - 2 ? 'halves' : size === across ? 'across' : 'down';
    // Small pictures on a landscape screen: give the board half the width and draw again at
    // the new size. Window resizes start the choice over.
    if (size < 34 && !$('stage').classList.contains('wide-board') && matchMedia('(orientation:landscape)').matches) { $('stage').classList.add('wide-board'); return renderStageStatus(); }
    // Still too small (a short phone on its side, browser and system bars showing): give the board
    // more of the width before falling back to scrolling.
    if (size < 16 && $('stage').classList.contains('wide-board') && !$('stage').classList.contains('wider-board')) { $('stage').classList.add('wider-board'); return renderStageStatus(); }
    if (size < 16) { size = 16; box.classList.add('scroll'); }   // tiny screens: readable + scroll
    let head = Math.round(size * 0.7);
    const tile = (L, r) => { const name = G.columns[L][r];
      return name ? '<div class="t' + (cs.has(name) ? ' on' : '') + '" style="--c:' + G.letter_colors[L] + ';height:' + size + 'px" title="' + esc(L + ' ' + name) + '" data-l="' + L + '" data-name="' + esc(name) + '">' + (T.icons[name] || '') + '</div>' : '<div style="height:' + size + 'px"></div>'; };
    const hdr = L => '<div class="h" style="background:' + G.letter_colors[L] + ';font-size:' + Math.round(head * 0.72) + 'px' + (mode === 'down' ? ';height:' + size + 'px' : '') + '">' + L + '</div>';
    const acrossBoard = (r0, r1) => {
      let h = '<div class="s-mb" style="grid-template-columns:repeat(5,' + size + 'px);grid-template-rows:' + head + 'px">' + G.letters.map(hdr).join('');
      for (let r = r0; r < r1; r++) G.letters.forEach(L => { h += tile(L, r); });
      return h + '</div>';
    };
    const draw = () => {
    head = Math.round(size * 0.7);
    let html;
    if (mode === 'down') {
      html = '<div class="s-mb" style="grid-template-columns:' + head + 'px repeat(' + k + ',' + size + 'px)">';
      G.letters.forEach(L => { html += hdr(L); for (let r = 0; r < k; r++) html += tile(L, r); });
      html += '</div>';
    } else if (mode === 'halves') {
      html = '<div class="s-mb2" style="gap:' + split + 'px">' + acrossBoard(0, half) + acrossBoard(half, k) + '</div>';
    } else html = acrossBoard(0, k);
    box.innerHTML = html;
    };
    draw();
    // Safety net: if the board still spills over on a real device, redraw before it's painted -
    // as halves when the sideways row didn't fit, otherwise a size smaller.
    // (the last tile's edge is checked too: a grid's fixed tracks can stick out of its own box)
    const spills = () => { const b = box.getBoundingClientRect(), ts = box.querySelectorAll('.t'), l = ts.length ? ts[ts.length - 1].getBoundingClientRect() : b;
      return box.scrollWidth > box.clientWidth || box.scrollHeight > box.clientHeight || l.right > b.right + 0.5 || l.bottom > b.bottom + 0.5; };
    for (let tries = 0; tries < 6 && !box.classList.contains('scroll') && spills(); tries++) {
      if (mode === 'down' && halves >= 16) { mode = 'halves'; size = halves; }
      else if (size > 16) size--;
      else break;
      draw();
    }
  } else {
    const log = anyCond ? winLog() : [], per = {};
    log.forEach(w => per[w.call] = (per[w.call] || 0) + 1);
    box.innerHTML = log.length
      ? '<ol class="s-wl">' + log.map(w => '<li data-no="' + w.no + '" role="button" tabindex="0"><span class="callno">Call #' + w.call + '</span><span class="card">Card ' + w.no + '</span><span>' +
          esc(w.met.join(' + ')) + '</span>' + (per[w.call] > 1 ? '<span class="tie">tie</span>' : '') + '</li>').join('') + '</ol>'
      : '<p class="s-note">' + (anyCond ? 'No winners yet' : 'No win condition ticked') + '</p>';
  }
}
// Tap a card number (Cards) or a winner (Winners) to pop up that card's bingo map.
var sCardNo = 0;
let bingoPaused = false;
let bingoTie = [];
function showBingoMoment(nos) {
  bingoTie = nos.slice(1);
  $('sCard').classList.add('bingo'); showStageCard(nos[0], true);
  if ($('auto').checked && !paused) { bingoPaused = true; setPaused(true); }
  $('sCard').querySelector('.s-card-in').scrollTop = 0;
  $('sCardBack').focus({preventScroll: true});
}
function showStageCard(no, keepFocus) {
  if (!keepFocus) $('sCard').classList.remove('bingo');
  sCardNo = no; const v = cardView(no);
  const w = $('sCard').classList.contains('bingo') && winLog().find(x => x.no === no);
  $('sCardT').textContent = 'Card #' + no + (w ? ' · ' + w.met.join(' + ') : '') +
    (w && bingoTie.length ? ' · tie with ' + (bingoTie.length === 1 ? 'Card ' : 'Cards ') + bingoTie.join(', ') : ''); $('sCardMini').innerHTML = v.mini;
  $('sCardV').innerHTML = v.verdict; $('sCardV').style.color = v.color; $('sCard').hidden = false; if (!keepFocus) $('sCardX').focus();
}
function hideStageCard() {
  sCardNo = 0; $('sCard').hidden = true; $('sCard').classList.remove('bingo');
  if (bingoPaused) { bingoPaused = false; if (paused) setPaused(false); }
}
$('sStatus').addEventListener('click', e => {
  const t = e.target.closest('[data-no]'); if (t) { showStageCard(+t.dataset.no); return; }
  const p = e.target.closest('.t[data-name]'); if (!p) return;
  if (p.closest('.named')) toggleCall(p.dataset.name); else showTip(p);
});
// Called board: tap a picture to see its letter and name for a moment.
let tipTimer = null;
function showTip(el) {
  const r = el.getBoundingClientRect(), tip = $('sTip');
  const on = called.includes(el.dataset.name); tip.dataset.name = el.dataset.name;
  tip.innerHTML = '<b style="color:color-mix(in srgb,' + G.letter_colors[el.dataset.l] + ' 55%, white)">' + el.dataset.l + '</b>' + esc(el.dataset.name) +
    '<button type="button" class="tipmark">' + ic('check') + (on ? 'Unmark' : 'Mark') + '</button>';
  tip.hidden = false;
  const half = tip.offsetWidth / 2 + 6, x = Math.min(Math.max(r.left + r.width / 2, half), innerWidth - half);
  tip.style.left = x + 'px'; tip.style.top = Math.max(r.top, tip.offsetHeight + 12) + 'px';
  clearTimeout(tipTimer); tipTimer = setTimeout(() => { tip.hidden = true; }, 4000);
}
$('sTip').addEventListener('click', e => { if (e.target.closest('.tipmark')) { const n = $('sTip').dataset.name; $('sTip').hidden = true; if (letterOf[n]) toggleCall(n); } });
window.addEventListener('resize', () => { $('sTip').hidden = true; if ($('stage').classList.contains('wide-board')) { $('stage').classList.remove('wide-board', 'wider-board'); renderStageStatus(); } });
$('sStatus').addEventListener('keydown', e => { const m = e.target.closest('.named .t[data-name]'); if (m && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); toggleCall(m.dataset.name); return; }
  const t = e.target.closest('[data-no]'); if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); showStageCard(+t.dataset.no); } });
$('sCardX').onclick = $('sCardBack').onclick = () => { hideStageCard(); if (!$('stage').hidden) $('sNext').focus(); };
$('sCard').onclick = e => { if (e.target === $('sCard')) hideStageCard(); };   // tap outside the card
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('sCard').hidden) { e.stopImmediatePropagation(); e.preventDefault(); hideStageCard(); } }, true);
const pickView = v => { const was = sShow; sView = v; sShow = true; store.set('view', v); store.set('viewShown', true); renderStageStatus(); if (!was) refitCall(); };
// ` or ~ steps through 1-5: Master, Called, Cards, Winners, panel hidden, then Master again.
function cycleView() {
  if (!sShow) pickView(VIEWS[0]);
  else if (sView === VIEWS[VIEWS.length - 1]) $('sEye').click();
  else pickView(VIEWS[VIEWS.indexOf(sView) + 1] || VIEWS[0]);
}
$('sViewCards').onclick = () => pickView('cards');
$('sViewWins').onclick = () => pickView('wins');
$('sViewBoard').onclick = () => pickView('board');
$('sViewCalled').onclick = () => pickView('called');
// Showing or hiding the panel changes the call area's size: fit the picture and recent calls again.
const refitCall = () => { fitName(); fitFact(); fitHalo(); placeRecent(); requestAnimationFrame(() => { fitHalo(); placeRecent(); }); };
$('sEye').onclick = () => { sShow = !sShow; store.set('viewShown', sShow); renderStageStatus(); refitCall(); };
// Re-fit when the window or panel changes size (e.g. the Controls drawer opens).
let fitQueued = false;
if ('ResizeObserver' in window) new ResizeObserver(() => { if (fitQueued) return; fitQueued = true; requestAnimationFrame(() => { fitQueued = false; renderStageStatus(); }); }).observe($('sStatus'));

function setDrawer(open) { $('sDrawer').hidden = !open; $('sCtl').setAttribute('aria-expanded', open); if (open && !$('info').hidden) setInfo(false); }
$('sCtl').onclick = () => setDrawer($('sDrawer').hidden);
// Esc closes the Controls drawer (or a picture-name tip).
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || $('stage').hidden || !$('help').hidden || !$('clearAsk').hidden || !$('qrBig').hidden || !$('sCard').hidden) return;
  if (!$('sDrawer').hidden) { e.stopImmediatePropagation(); e.preventDefault(); setDrawer(false); $('sCtl').focus(); }
  else if (!$('sTip').hidden) { e.stopImmediatePropagation(); e.preventDefault(); $('sTip').hidden = true; }
}, true);
$('sDrawerX').onclick = () => { setDrawer(false); $('sCtl').focus(); };
// "· # cards have bingo" on the presenter count line can be turned off (remembered).
$('sBingoPop').checked = store.get('bingoPop');
$('sBingoPop').onchange = () => store.set('bingoPop', $('sBingoPop').checked);
$('sDark').checked = store.get('dark');
const applyDark = () => $('stage').classList.toggle('dark', $('sDark').checked);
$('sDark').onchange = () => { store.set('dark', $('sDark').checked); applyDark(); };
applyDark();
$('sShowCount').checked = store.get('showCount');
$('sShowCount').onchange = () => { store.set('showCount', $('sShowCount').checked); renderStageStatus(); };
// The caller screen (#stage): opened at start-up on every device; Full Screen is requestFullscreen on
// it, so every pop-up and panel lives inside it.
function openStage() {
  $('stage').hidden = false;
  document.body.style.overflow = 'hidden';
  setDrawer(false);
  document.body.classList.add('presenting');
  renderStage(); drawCountdown();
  requestAnimationFrame(() => { document.body.style.setProperty('--sbar', document.querySelector('.s-bar').offsetHeight + 'px');
                                document.body.style.setProperty('--stop', ($('sTop').offsetHeight + 6) + 'px'); });
  if ($('info').hidden) $('sNext').focus();
  requestAnimationFrame(() => { if (!$('stage').hidden) renderStage(); });
  updateWakeLock();
}
function goFullscreen() { try { const p = $('stage').requestFullscreen && $('stage').requestFullscreen(); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
// Full Screen: the same screen without the browser around it (F toggles). Esc leaves it.
function toggleFull() {
  if (document.fullscreenElement) { try { document.exitFullscreen().catch(() => {}); } catch (e) {} }
  else goFullscreen();
}
function showFullBtn() {
  const on = !!document.fullscreenElement;
  $('sFull').innerHTML = ic(on ? 'full-exit' : 'full') + '<span class="lbl">' + (on ? 'Exit Full Screen' : 'Full Screen') + '</span>';
  $('sFull').setAttribute('aria-label', on ? 'Exit Full Screen' : 'Full Screen');
  $('sFull').hidden = !document.fullscreenEnabled;   // e.g. iPhone Safari has no full screen for pages
}
showFullBtn();
$('sFull').onclick = toggleFull;
$('sSetup').onclick = $('sSetupG').onclick = () => setInfo($('info').hidden);
$('sNext').onclick = () => { if (nHeld) { nHeld = false; return; } next(); };
// Leaving full screen (Esc, the button, a dark phone screen) closes any open pop-up too: the
// browser may take the Esc itself, so the page never sees it.
document.addEventListener('fullscreenchange', () => {
  showFullBtn(); updateWakeLock();
  // Chrome and Edge: Keyboard Lock hands Esc to the page in full screen, so Esc closes the top
  // pop-up first and only leaves full screen when nothing is open (holding Esc always leaves).
  // Other browsers take Esc themselves: leaving full screen then closes any open pop-up too.
  try { if (document.fullscreenElement) { if (navigator.keyboard && navigator.keyboard.lock) navigator.keyboard.lock(['Escape']).catch(() => {}); }
        else if (navigator.keyboard && navigator.keyboard.unlock) navigator.keyboard.unlock(); } catch (err) {}
  if (!document.fullscreenElement) closePresenterPopups();
});
let lastPopupEsc = 0;
// window capture runs before every other key handler: note when Esc lands while a pop-up is open
window.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('stage').hidden && (['sCard', 'qrBig', 'clearAsk', 'help', 'sDrawer', 'info'].some(id => !$(id).hidden))) lastPopupEsc = Date.now(); }, true);
function closePresenterPopups() {
  const open = ['sCard', 'qrBig', 'clearAsk', 'help', 'sDrawer', 'info'].filter(id => !$(id).hidden);
  if (!$('info').hidden) setInfo(false);
  if (!$('sCard').hidden) hideStageCard();
  if (!$('qrBig').hidden) showQrBig(false);
  if (!$('clearAsk').hidden) setClearAsk(false);
  if (!$('help').hidden) setHelp(false);
  if (!$('sDrawer').hidden) setDrawer(false);
  return open.length > 0;
}
document.addEventListener('keydown', e => {
  // e.defaultPrevented: another handler already used this key (e.g. Esc closed a pop-up)
  if (e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented || !$('help').hidden || !$('clearAsk').hidden) return;
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
  if (document.body.classList.contains('player')) return;   // a player card has its own Esc (menu, picker)
  if (!$('sCard').hidden && $('sCard').classList.contains('bingo') && e.key !== 'Escape') return;   // bingo moment: Back to Calling first
  if (e.key === 'f' || e.key === 'F') { e.preventDefault(); toggleFull(); }
  // Esc that no pop-up used: leave full screen (with Keyboard Lock the browser no longer does it)
  else if (e.key === 'Escape' && document.fullscreenElement && ['sCard', 'qrBig', 'clearAsk', 'help', 'sDrawer', 'info', 'sTip'].every(id => $(id).hidden)) {
    e.preventDefault(); try { document.exitFullscreen().catch(() => {}); } catch (err) {}
  }
});

// Game setup panel: which set is loaded, printing and info (kept off the calling screen)
function setInfo(open, quiet) { $('info').hidden = !open; $('sSetup').setAttribute('aria-expanded', open); if (open) setDrawer(false); if (open && !quiet) $('infoX').focus(); if (!open) fileError(''); }
// Closing Game Setup returns to the calling screen with focus on Controls (where its button lives).
$('infoClose').onclick = $('infoX').onclick = () => { setInfo(false); $('sCtl').focus(); };
document.addEventListener('keydown', e => {   // Esc closes Game Setup when it's the top layer
  if (e.key !== 'Escape' || $('info').hidden || e.defaultPrevented || ['help', 'clearAsk', 'qrBig', 'sCard'].some(id => !$(id).hidden)) return;
  e.preventDefault(); setInfo(false); $('sCtl').focus();
});

// card checker. Win conditions (any combination):
//   Line         - any of the 12 lines: 5 rows, 5 columns, 2 diagonals
//   Four Corners - squares 0, 4, 20, 24
//   Cover All    - all 25 squares
// FREE (null) always counts as marked.
const LINES = [];
for (let i = 0; i < 5; i++) { LINES.push([0,1,2,3,4].map(c => i * 5 + c)); LINES.push([0,1,2,3,4].map(r => r * 5 + i)); }
LINES.push([0,6,12,18,24]); LINES.push([4,8,12,16,20]);
// Everything else about a pattern comes from its row in WINS (the WIN_PATTERNS table in caller.py).
// Shape patterns (every pattern but Line): [checkbox id, link key, name in messages, cells]
const SHAPES = WINS.filter(w => !w.any_line).map(w => [w.id, w.key, w.says, w.cells]);
const LINE = WINS.find(w => w.any_line);   // the one pattern with many ways to win: any of LINES
const WIN_IDS = WINS.map(w => w.id);
const savedWins = store.get('wins');
WIN_IDS.forEach(id => { $(id).checked = !!savedWins[id]; $(id).onchange = () => { store.set('wins', Object.fromEntries(WIN_IDS.map(k => [k, $(k).checked]))); updateWinners(false); renderPlayerQr(); renderStage(); }; });
// Does a card win under the ticked conditions? Returns what it met and which squares.
function evalCard(card, calledSet) {
  const cs = calledSet || new Set(called);
  const hit = card.map(n => n === null || cs.has(n));
  const full = cells => cells.every(i => hit[i]);
  const met = [], winCells = new Set();
  if ($(LINE.id).checked) {
    const lines = LINES.filter(full);
    if (lines.length) { met.push(lines.length > 1 ? lines.length + ' lines' : LINE.says); lines.flat().forEach(i => winCells.add(i)); }
  }
  SHAPES.forEach(([id, , name, cells]) => { if ($(id).checked && full(cells)) { met.push(name); cells.forEach(i => winCells.add(i)); } });
  return {hit, met, winCells};
}

// Which cards have bingo after each call; new winners get the chime and the bingo moment.
// Callers redraw the screen afterwards (renderStage), which draws the tabs panel once.
let prevWinners = new Set();
function updateWinners(flashNew) {
  if (!G) return;
  const winners = new Set(), cs = new Set(called);
  G.cards.forEach((card, i) => { if (evalCard(card, cs).met.length > 0) winners.add(i + 1); });
  const fresh = [...winners].filter(no => !prevWinners.has(no));
  prevWinners = winners;
  if (flashNew && fresh.length) announceWinners(fresh);
}
// Winners log: for each card, the call number on which it FIRST won (under the ticked
// conditions). Worked out from the call order, so it stays right after undo or changes.
function winLog() {
  const at = {}; called.forEach((n, i) => at[n] = i + 1);          // picture -> call number
  const pats = [];
  WINS.forEach(w => {
    if (!$(w.id).checked) return;
    if (w.any_line) LINES.forEach(l => pats.push([w.name, l])); else pats.push([w.name, w.cells]);
  });
  const out = [];
  G.cards.forEach((card, i) => {
    const when = cells => Math.max(0, ...cells.map(c => card[c] === null ? 0 : (at[card[c]] || Infinity)));
    let best = Infinity, names = [];
    pats.forEach(([name, cells]) => {
      const w = when(cells);
      if (w < best) { best = w; names = [name]; } else if (w === best && w !== Infinity && !names.includes(name)) names.push(name);
    });
    if (best !== Infinity) out.push({no: i + 1, call: best, met: names});
  });
  return out.sort((a, b) => a.call - b.call || a.no - b.no);
}

// New winner: a short two-note chime and a banner (optional).
let actx = null;
function chime() {
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    if (actx.state === 'suspended') actx.resume();
    [[784, 0], [1047, 0.16]].forEach(([f, t]) => {
      const o = actx.createOscillator(), g = actx.createGain(), at = actx.currentTime + t;
      o.type = 'sine'; o.frequency.value = f; o.connect(g); g.connect(actx.destination);
      g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(0.18, at + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, at + 0.45);
      o.start(at); o.stop(at + 0.5);
    });
  } catch (e) {}
}
let toastTimer = null;
function toast(html) {
  $('toast').innerHTML = html; $('toast').classList.add('show');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => $('toast').classList.remove('show'), 6000);
}
function announceWinners(nos) {
  if (!$('chime').checked) return;
  const log = winLog(), info = no => (log.find(w => w.no === no) || {met: []}).met.join(' + ');
  const txt = nos.length === 1 ? 'BINGO! Card ' + nos[0] + ' — ' + esc(info(nos[0]))
                               : 'BINGO! Cards ' + nos.join(', ') + ' (tie)';
  if (!$('stage').hidden && $('sBingoPop').checked) showBingoMoment(nos);   // presenter: the big bingo moment (can be turned off)
  else toast(ic('trophy') + '<span>' + txt + '</span>');
  chime();
}
$('chime').checked = store.get('chime');
$('chime').onchange = () => store.set('chime', $('chime').checked);
// Fun facts show under the picture name, and are never read aloud.
$('showFacts').checked = store.get('facts');
$('showFacts').onchange = () => { store.set('facts', $('showFacts').checked); renderStage(); };

// Collapsible sections: the triangle hides/shows a section; state remembered.
const SECTIONS = {call: () => [$('callBody')], game: () => [$('gameBody')]};
const collapsed = store.get('collapsed');
function applySection(key) {
  const shut = !!collapsed[key];
  document.querySelectorAll('.tog[data-sec="' + key + '"]').forEach(b => b.setAttribute('aria-expanded', !shut));
  SECTIONS[key]().forEach(el => { el.hidden = shut; });
}
document.querySelectorAll('.tog[data-sec]').forEach(b => b.onclick = () => {
  const k = b.dataset.sec;
  collapsed[k] = !collapsed[k]; store.set('collapsed', collapsed); applySection(k);
});
Object.keys(SECTIONS).forEach(applySection);


// One card's bingo map and verdict (the card pop-up).
function cardView(no) {
  const card = G.cards[no - 1];
  if (!card) return {mini: '', verdict: 'Card #' + (no || '?') + " isn't in this set (1–" + G.cards.length + ').', color: ''};
  const {hit, met, winCells} = evalCard(card);
  const noNames = G.labels === false;   // names off (e.g. numbers): the picture is enough
  let html = '<div class="mini' + (noNames ? ' nolabels' : '') + '">' + G.letters.map(L => '<div class="lh" style="background:' + G.letter_colors[L] + '">' + L + '</div>').join('');
  card.forEach((n, i) => {
    const cls = (winCells.has(i) ? 'win' : hit[i] ? 'hit' : '') + (n === null ? ' free' : '');
    html += '<div class="' + cls + '" style="--c:' + G.letter_colors[G.letters[i % G.letters.length]] + '">' + (n === null ? esc(G.free_top) : (T.icons[n] || '') + (noNames ? '' : '<span>' + esc(n) + '</span>')) + '</div>';
  });
  html += '</div>';
  const marked = hit.filter(Boolean).length;
  if (!WIN_IDS.some(id => $(id).checked)) return {mini: html, verdict: 'Pick at least one pattern in Game Settings → Win With.', color: ''};
  return {mini: html, color: met.length ? G.colors.frame_outer : '',
          verdict: met.length ? ic('check-circle') + '<span>BINGO! Card #' + no + ' has ' + esc(met.join(' + ')) + '.</span>'
                              : '<span>No bingo yet — ' + marked + ' of 25 squares marked.</span>'};
}

// library picker: Theme -> Saved set, plus loading any game.json
// Switching theme comes back to the set last used in that theme, not its first one, so a caller who
// printed (say) Baby Girl and looks at another theme doesn't land on Baby Boy.
// ?theme=slug or slug/preset: that theme's set last used here if it fits, else its biggest one.
function linkGame(want) {
  want = String(want).toLowerCase();
  const exact = DATA.games.find(g => g.id.toLowerCase() === want); if (exact) return exact;   // a whole set id
  const [slug, preset] = want.split('/');
  let cand = DATA.games.filter(g => g.theme === slug && (!preset || g.preset === preset));
  if (!cand.length) cand = DATA.games.filter(g => g.theme === slug);   // a style that isn't there: still that theme
  if (!cand.length) return null;
  const last = cand.find(g => g.id === store.get('themeSet', slug));
  return last || cand.reduce((a, b) => picsOf(b) > picsOf(a) || (picsOf(b) === picsOf(a) && b.cards.length > a.cards.length) ? b : a);
}
function gameLink() {   // this page, opening on this exact set (just the theme when it has only one)
  const one = DATA.games.filter(g => g.theme === G.theme).length === 1;
  return playerBase() + '?theme=' + (one ? G.theme : G.id).split('/').map(encodeURIComponent).join('/');
}
function pickTheme(slug) { fillSets(slug, store.get('themeSet', slug)); }
// The gallery and set box in Game Setup mirror #themeSel / #setSel (hidden), which stay the one
// source of truth. A theme with one set shows a single line; styles with one length each show as
// cards; otherwise each style is a row of picture-count chips (Standard Bingo).
const picsOf = g => g.letters.reduce((n, L) => n + g.columns[L].length, 0);
const lenWord = n => n / 5 <= 8 ? 'Quick' : n / 5 <= 12 ? 'Medium' : 'Full';
function themeThumb(slug) {
  const th = DATA.themes[slug] || {};
  if (th.thumb) return th.thumb;
  const a = Object.values(th.art || {})[0];
  return a ? Object.values(a.icons)[0] || '' : '';
}
function renderPick() {
  if (!DATA.library || !G) return;
  $('gameLinkRow').hidden = false;
  const slugs = [...$('themeSel').options].map(o => o.value);
  $('gal').innerHTML = slugs.map(s => { const n = DATA.games.filter(g => g.theme === s).length;
    return '<button type="button" class="gtile" data-theme="' + esc(s) + '" aria-pressed="' + (s === G.theme) + '"><span class="gth">' + themeThumb(s) +
      '</span><b>' + esc((DATA.themes[s] || {}).name || s) + '</b><span>' + n + (n === 1 ? ' set' : ' sets') + '</span></button>'; }).join('');
  const games = DATA.games.filter(g => g.theme === G.theme);
  const opened = g => /\(opened\)$/.test(g.label || '');
  const thName = (DATA.themes[G.theme] || {}).name || G.title;
  const styleOf = g => g.set_name || (opened(g) ? g.label.replace(/\s*\(opened\)$/, '') : thName);
  const tag = g => opened(g) ? '<span class="gtag">Opened</span>' : '';
  const groups = new Map();
  games.forEach(g => { const k = styleOf(g); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(g); });
  groups.forEach(v => v.sort((a, b) => picsOf(a) - picsOf(b)));
  let h = '';
  if (games.length === 1) h = '<div class="gone"><span class="ok">' + ic('check') + '</span><span><b>' + esc((DATA.themes[G.theme] || {}).name || G.title) + '</b><small>' +
    picsOf(G) + ' pictures · ' + G.cards.length + ' cards · the only set</small></span></div>';
  else if ([...groups.values()].every(v => v.length === 1)) h = '<div class="gcards">' + games.map(g => '<button type="button" class="gcard" data-set="' + esc(g.id) + '" aria-pressed="' + (g.id === G.id) + '"><b>' +
    esc(styleOf(g)) + tag(g) + '</b>' + (g.set_note ? '<small>' + esc(g.set_note) + '</small>' : '') + '<i>' + picsOf(g) + ' pictures</i></button>').join('') + '</div>';
  else {
    groups.forEach((v, k) => { h += '<div class="gsrow"><div class="gsn"><b>' + esc(k) + '</b>' + (v[0].set_note ? '<small>' + esc(v[0].set_note) + '</small>' : '') + '</div><div class="gchips">' +
      v.map(g => { const twin = v.some(x => x !== g && picsOf(x) === picsOf(g));   // same size twice: say what differs
        const small = opened(g) ? 'Opened' : twin ? g.cards.length + ' cards' : lenWord(picsOf(g));
        return '<button type="button" class="gchip" data-set="' + esc(g.id) + '" aria-pressed="' + (g.id === G.id) + '" aria-label="' +
          esc(k + ', ' + picsOf(g) + ' pictures' + (twin || opened(g) ? ', ' + small : '')) + '"><b>' + picsOf(g) + '</b><small>' + small + '</small></button>'; }).join('') + '</div></div>'; });
    h += '<p class="note">Pictures = how many get called: more pictures, a longer game.</p>';
  }
  $('setBox').innerHTML = h;
}
$('gal').onclick = e => {
  const b = e.target.closest('[data-theme]'); if (!b) return;
  const s = b.dataset.theme;
  if (s !== G.theme) { $('themeSel').value = s; pickTheme(s); }
  const nb = $('gal').querySelector('[data-theme="' + CSS.escape(s) + '"]'); if (nb) nb.focus();   // the tile was redrawn
};
$('setBox').onclick = e => {
  const b = e.target.closest('[data-set]'); if (!b) return;
  const id = b.dataset.set;
  if (id !== G.id) { $('setSel').value = id; load(DATA.games.find(g => g.id === id)); }
  const nb = $('setBox').querySelector('[data-set="' + CSS.escape(id) + '"]'); if (nb) nb.focus();
};
function fillSets(themeSlug, pickId) {
  const games = DATA.games.filter(g => g.theme === themeSlug);
  $('setSel').innerHTML = games.map(g => '<option value="' + esc(g.id) + '">' + esc(g.label) + ' · ' + g.cards.length + ' cards</option>').join('');
  const g = games.find(x => x.id === pickId) || games[0];
  $('setSel').value = g.id; load(g);
}
{
  const src = DATA.source || {}, el = $('source');
  let html = DATA.library ? 'Games built into this page' : 'This game is built into this page';
  if (src.repo) html += ' from <a href="' + esc(src.repo) + '" target="_blank" rel="noopener">' + esc(src.repo.replace(/^https?:\/\//, '')) + '</a>';
  if (src.updated) html += ' · library updated <span style="white-space:nowrap">' + esc(src.updated) + '</span>';
  if (src.app) html += ' · app version <b id="appVer" style="white-space:nowrap">' + esc(src.app) + '</b>';
  el.innerHTML = html + '.';
  const repo = src.repo || 'https://github.com/bh-automates/BingoGenerator';
  $('skillZip').href = repo + '/raw/main/skill/picture-bingo-generator.zip';
  $('repoZip').href = repo;
  $('tourLink').href = tourHref(repo, location.protocol, !!DATA.library);
}
// How It Works (tour.html) sits beside the online caller on GitHub Pages: github.com/OWNER/REPO ->
// OWNER.github.io/REPO/tour.html (a user-site repo, OWNER.github.io, is served at its root). A
// downloaded copy opens the tour.html beside it instead, so it works offline: the library page is at
// the repo root, a set's caller.html four folders down (library/<theme>/generations/<set>/).
function tourHref(repo, protocol, library) {
  if (protocol === 'file:') return library ? 'tour.html' : '../../../../tour.html';
  const m = /^https:\/\/github\.com\/([^/]+)\/([^/#?]+)/.exec(repo || '');
  if (!m) return 'https://bh-automates.github.io/BingoGenerator/tour.html';
  return /\.github\.io$/i.test(m[2]) ? 'https://' + m[2].toLowerCase() + '/tour.html'
    : 'https://' + m[1].toLowerCase() + '.github.io/' + m[2] + '/tour.html';
}
// Open game file: works on every caller page. A game.json carries its own pictures,
// so sets from any theme (or anyone) can be loaded.
$('openWrap').hidden = false;
$('openBtn').onclick = () => $('file').click();
// A file that can't be used says why under the button and leaves Game Setup open to try another.
function fileError(msg) { $('fileErr').textContent = msg; $('fileErr').hidden = !msg; if (msg) $('file').value = ''; }
$('file').onchange = async () => {
  const f = $('file').files[0]; if (!f) return;
  fileError('');   // clear an old message now, not after the read
  let text = null;
  try { text = await f.text(); } catch (e) {}
  openGameText(text, f.name);
  $('file').value = '';
};
// Add an opened game.json to the page and load it (the test copy calls this directly).
function openGameText(text, fname) {
  fileError('');
  try {
    const g = JSON.parse(text);
    if (!g.columns || !g.cards || !g.letters) throw new Error('not a game.json');
    if (g.assets) {                         // pictures travel inside game.json
      const th = DATA.themes[g.theme] || (DATA.themes[g.theme] = {name: g.assets.name, art: {}});
      const a = th.art[artKey(g)] || (th.art[artKey(g)] = {icons: {}, scenes: {}});
      Object.assign(a.icons, g.assets.icons || {});
      (g.assets.scene_names || []).forEach((n, i) => { if (g.assets.scenes && g.assets.scenes[i] && !a.scenes[n]) a.scenes[n] = g.assets.scenes[i]; });
      g.scenes = g.assets.scene_names || g.scenes || [];
      delete g.assets;
      if (![...$('themeSel').options].some(o => o.value === g.theme))
        $('themeSel').insertAdjacentHTML('beforeend', '<option value="' + esc(g.theme) + '">' + esc(th.name) + '</option>');
    }
    const art = themeArt(g);
    if (!DATA.themes[g.theme] || g.letters.some(L => (g.columns[L] || []).some(n => !art.icons[n]))) {
      fileError('That file is missing some pictures. Rebuild it with the latest generator, or open its own caller.html.'); return;
    }
    g.id = g.id || (g.theme + '/' + fname); g.label = (g.label || fname) + ' (opened)';
    if (!DATA.library) { DATA.library = true; $('fixed').hidden = true; $('pick').hidden = false;
      const slugs = [...new Set(DATA.games.map(x => x.theme).concat(g.theme))];
      $('themeSel').innerHTML = slugs.map(s => '<option value="' + esc(s) + '">' + esc(DATA.themes[s].name) + '</option>').join('');
      $('themeSel').onchange = () => pickTheme($('themeSel').value);
      $('setSel').onchange = () => load(DATA.games.find(x => x.id === $('setSel').value)); }
    DATA.games.push(g); $('themeSel').value = g.theme; fillSets(g.theme, g.id); setInfo(false);
  } catch (e) { fileError('Couldn’t read that file. Choose a game.json from a saved set.'); }
}


// Installable app: register the offline worker and show "Install app" when the browser offers it.
// ---------- Player cards ----------
// A player link is this page + ?play=<set id>&win=line,corners,cover. The player picks a card
// number (the same cards as the printed ones), taps pictures as they're called, and sees BINGO.
const WIN_KEYS = Object.fromEntries(WINS.map(w => [w.id, w.key]));
function playerBase() {
  if (/^https?:$/.test(location.protocol)) return location.origin + location.pathname;
  const m = /github\.com\/([^/]+)\/([^/?#]+)/.exec((DATA.source || {}).repo || '');   // opened from a file: use GitHub Pages
  return m ? 'https://' + m[1].toLowerCase() + '.github.io/' + m[2] + '/' : '';
}
function playerLink() {
  const base = playerBase(); if (!base || !G) return '';
  const win = WIN_IDS.filter(id => $(id).checked).map(id => WIN_KEYS[id]).join(',') || 'line';
  return base + '?play=' + encodeURIComponent(G.id) + '&win=' + win;
}
function renderPlayerQr() {
  const link = playerLink(), builtIn = G && !/\(opened\)$/.test(G.label || '');
  $('plQr').innerHTML = link && builtIn ? QR.svg(link) : '';
  $('plQr').hidden = !(link && builtIn);
  ['plBig', 'plCopy', 'plShare'].forEach(id => { $(id).disabled = !(link && builtIn); });
  $('plShare').hidden = !navigator.share;
  if (!builtIn) $('plNote').textContent = 'Player links only work for sets built into this page, not ones opened from a file.';
  else if (!link) $('plNote').textContent = 'Player links need the online caller (GitHub Pages).';
}
function showQrBig(open) {
  $('qrBig').hidden = !open; if (!open) return;
  $('qrBigCode').innerHTML = QR.svg(playerLink());
  $('qrBigT').textContent = G.title + ' ' + G.subtitle;
  $('qrBigSub').textContent = 'Cards 1–' + G.cards.length + ' · use your printed card number, or pick one at random';
  $('qrBigX').focus();
}
$('plBig').onclick = () => showQrBig(true);
// Get Latest Version: drop the offline copy (service worker and its caches) and reload past the
// browser's own cache. Reset This Device (two taps) also clears everything this page saved here.
async function clearOffline() {   // never waits more than 2 s: some pages (a file on disk) never answer
  const work = (async () => {
    try { if (navigator.serviceWorker) for (const r of await navigator.serviceWorker.getRegistrations()) await r.unregister(); } catch (e) {}
    try { if (window.caches) for (const k of await caches.keys()) await caches.delete(k); } catch (e) {}
  })();
  await Promise.race([work, new Promise(r => setTimeout(r, 2000))]);
}
let goTo = url => location.replace(url);   // the test copy swaps this out (tests/run_ui.py)
function reloadFresh() { const u = new URL(location.href); u.searchParams.set('fresh', Date.now()); goTo(u.href); }
async function online() {   // can we reach the page right now? (a page opened from disk has nothing to check)
  if (!/^https?:$/.test(location.protocol)) return true;
  try {
    const u = new URL(location.href); u.searchParams.set('fresh', Date.now());
    const res = await Promise.race([fetch(u.href, {cache: 'no-store'}), new Promise((_, no) => setTimeout(no, 6000))]);
    return res.ok;
  } catch (e) { return false; }
}
async function getLatest(wipe) {
  if (!await online()) { flash('Offline: the saved copy stays until you’re connected'); return; }   // never drop the only copy
  await clearOffline();
  if (wipe) { try { Object.keys(localStorage).filter(k => /^bingo-(caller|player):/.test(k)).forEach(k => localStorage.removeItem(k)); } catch (e) {} }
  reloadFresh();
}
$('freshBtn').onclick = () => getLatest(false);
let wipeArmed = null;
$('wipeBtn').onclick = () => {
  const b = $('wipeBtn');
  if (!wipeArmed) { b.classList.add('armed'); wipeArmed = setTimeout(() => { wipeArmed = null; b.classList.remove('armed'); }, 3000); return; }
  clearTimeout(wipeArmed); wipeArmed = null; b.classList.remove('armed'); getLatest(true);
};
if (new URLSearchParams(location.search).has('fresh')) {   // tidy the address bar after a fresh reload
  const u = new URL(location.href); u.searchParams.delete('fresh'); try { history.replaceState(null, '', u.href); } catch (e) {}
}
$('dQr').onclick = () => { setDrawer(false); showQrBig(true); };
$('plQr').onclick = () => showQrBig(true);
$('plQr').onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showQrBig(true); } };
$('qrBigX').onclick = () => showQrBig(false);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('qrBig').hidden) { e.stopImmediatePropagation(); showQrBig(false); } }, true);
// Copy to the clipboard; the old textarea way when the clipboard API refuses or never answers.
async function copyText(text) {
  try { await Promise.race([navigator.clipboard.writeText(text), new Promise((_, no) => setTimeout(no, 1500))]); return; } catch (e) {}
  const t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (x) {} t.remove();
}
$('plCopy').onclick = async () => {
  await copyText(playerLink());
  $('plCopy').innerHTML = ic('check') + 'Copied'; setTimeout(() => { $('plCopy').innerHTML = ic('copy') + 'Copy Link'; }, 1800);
};
$('gameLink').onclick = async () => {
  await copyText(gameLink());
  const b = $('gameLink'); b.innerHTML = ic('check') + '<span>Copied</span>'; setTimeout(() => { b.innerHTML = ic('copy') + '<span>Copy Link to This Game</span>'; }, 1800);
};
$('plShare').onclick = () => { try { navigator.share({title: G.title + ' ' + G.subtitle, text: 'Join the bingo game', url: playerLink()}).catch(() => {}); } catch (e) {} };

// The player's own screen. One card, or two side by side on a phone held sideways (upright, tabs
// switch between them). PL.slots[k] = {no, marks:Set, at, won}; PL.cur = the card shown upright.
let PL = null;
const pKey = no => G.id + ':' + no;        // the tail of a card's row in SAVED ('marks')
const SLOT_KEY = ['card', 'card2'];       // the SAVED rows for the player's first and second card
const sideways = () => matchMedia('(orientation:landscape)').matches;
function playerEval(card, marks, wins) {
  const hit = card.map((n, i) => n === null || marks.has(i)), full = cells => cells.every(i => hit[i]);
  const met = [], winCells = new Set();
  if (wins.includes(LINE.key)) { const ls = LINES.filter(full); if (ls.length) { met.push(ls.length > 1 ? ls.length + ' lines' : LINE.says); ls.flat().forEach(i => winCells.add(i)); } }
  SHAPES.forEach(([, key, name, cells]) => { if (wins.includes(key) && full(cells)) { met.push(name); cells.forEach(i => winCells.add(i)); } });
  return {met, winCells};
}
function cardHtml(sl, ev) {
  const no = sl.no, card = G.cards[no - 1], k = G.letters.length;
  const sc = T.scenes.length ? T.scenes[(no - 1) % T.scenes.length] : '';
  const c = G.colors, f = G.fonts || {};
  let h = '<div class="pc' + (sc ? ' scened' : '') + (G.labels === false ? ' nolabels' : '') + '" style="--fo:' + c.frame_outer + ';--fi:' + c.frame_inner + '">' +
    (sc ? sc.replace('<svg', '<svg class="scene" preserveAspectRatio="xMidYMid slice"') : '');
  if (G.header !== false) h += '<div class="pc-top" style="font-family:\'' + esc(f.title || 'Lora') + '\',Lora,Georgia,serif"><div class="pc-ttl" style="color:' + c.title_color + '">' + esc(G.title) + '</div><div class="pc-ttl2" style="color:' + c.subtitle_color + '">' + esc(G.subtitle) + '</div></div>';
  else if (sc) h += '<div class="pc-top"></div>';
  h += '<div class="pc-letters">' + G.letters.map(L => '<div class="pc-lt" style="color:' + G.letter_colors[L] + ';border-color:' + G.letter_colors[L] + '">' + L + '</div>').join('') + '</div><div class="pc-grid">';
  card.forEach((n, i) => {
    const L = G.letters[i % k], win = ev.winCells.has(i) ? ' win' : '';
    if (n === null) h += '<div class="pc-cell pc-free' + win + '"><div class="fr" style="color:' + (c.free_top_color || c.frame_inner) + '">' + esc(G.free_top) + '</div>' +
      '<div class="fs" style="color:' + (c.free_bottom_color || c.frame_outer) + ';font-family:\'' + esc(f.free_bottom || 'Lora') + '\',\'Lora\',cursive;font-style:italic">' + esc(G.free_bottom) + '</div></div>';
    else h += '<button type="button" class="pc-cell' + (sl.marks.has(i) ? ' on' : '') + win + '" data-i="' + i + '" style="--c:' + G.letter_colors[L] + '" aria-pressed="' + sl.marks.has(i) + '" aria-label="' + esc(L + ' ' + n) + '">' +
      (T.icons[n] || '') + (G.labels === false ? '' : '<span class="pc-nm">' + esc(n) + '</span>') + '</button>';
  });
  return h + '</div><div class="pc-foot">Card #' + no + '</div></div>';
}
function renderPlayer(fresh) {
  const S = PL.slots, two = S.length > 1;
  if (PL.cur >= S.length) PL.cur = 0;
  $('player').classList.toggle('two', two); $('player').dataset.cur = PL.cur;
  $('player').classList.toggle('nohead', !$('pHead').checked);
  $('pCardBtn2').hidden = !two;
  $('pAdd2').hidden = !S.length || two; $('pDrop2').hidden = !two;
  if (two) $('pDrop2L').textContent = 'Remove Card #' + S[1].no;
  if (!S.length) { $('pCard').innerHTML = $('pCard2').innerHTML = ''; $('pBingo').hidden = true; $('pCardBtn').textContent = 'Choose a Card'; return; }
  const evs = S.map(sl => playerEval(G.cards[sl.no - 1], sl.marks, PL.wins));
  $('pCard').innerHTML = cardHtml(S[0], evs[0]);
  $('pCard2').innerHTML = two ? cardHtml(S[1], evs[1]) : '';
  [$('pCardBtn'), $('pCardBtn2')].forEach((b, k) => { if (!S[k]) return;
    b.innerHTML = '<span class="cl">Card&nbsp;</span>#' + S[k].no + ' ▾'; b.classList.toggle('cur', two && PL.cur === k);
    b.setAttribute('aria-label', 'Card #' + S[k].no + (two ? (PL.cur === k ? ', shown, tap to change' : ', tap to show') : ', tap to change')); });
  const won = S.map((sl, k) => [sl, evs[k]]).filter(([, ev]) => ev.met.length);
  $('pBingo').hidden = !won.length;
  if (won.length) $('pBingo').innerHTML = 'BINGO! ' + (two ? 'Card #' + won.map(([sl]) => sl.no).join(' and #') : 'You have ' + esc(won[0][1].met.join(' + '))) +
    '<small>Show card #' + won.map(([sl]) => sl.no).join(' and #') + ' to the caller</small>';
  if (fresh && won.some(([sl]) => !sl.won)) { try { navigator.vibrate && navigator.vibrate([120, 60, 120]); } catch (e) {} }
  S.forEach((sl, k) => { sl.won = evs[k].met.length > 0; });
  fitPlayer();
}
// Sideways: the cards fill the height (no scrolling), side by side. A card's sizes are in cqw, so its
// height grows with its width: measure once at a set width, then scale. Upright, the width decides.
function fitPlayer() {
  const box = $('pCards'), cards = [$('pCard'), $('pCard2')].filter(c => c.firstChild && c.offsetParent);
  [$('pCard'), $('pCard2')].forEach(c => { c.style.width = ''; });
  if (!sideways() || !cards.length) return;
  const n = cards.length, gap = parseFloat(getComputedStyle(box).columnGap) || 0;
  const W = (box.clientWidth - gap * (n - 1)) / n, H = box.clientHeight;
  cards.forEach(c => { c.style.width = '300px'; });
  const h = Math.max(...cards.map(c => c.offsetHeight));
  let w = Math.floor(Math.min(W, 300 * H / h));
  cards.forEach(c => { c.style.width = w + 'px'; });
  const h2 = Math.max(...cards.map(c => c.offsetHeight));
  if (h2 > H) { w = Math.floor(w * H / h2) - 1; cards.forEach(c => { c.style.width = w + 'px'; }); }
}
function savePlayer(k) {
  const sl = PL.slots[k]; if (!sl) return;
  sl.at = Date.now(); store.set('marks', {marks: [...sl.marks], at: sl.at}, pKey(sl.no)); store.set(SLOT_KEY[k], sl.no, G.id);
}
// Marks with no change for STALE_MS (or saved before marks carried a time) are from an earlier game.
function playerMarks(no) {
  const v = store.get('marks', pKey(no));
  return v && !Array.isArray(v) && Array.isArray(v.marks) && !isOld(v.at) ? {marks: v.marks, at: v.at} : {marks: [], at: 0};
}
function playerFreshIfOld() {
  let any = false;
  PL.slots.forEach((sl, k) => { if (sl.marks.size && isOld(sl.at)) { sl.marks = new Set(); sl.won = false; savePlayer(k); any = true; } });
  return any;
}
function slotFor(no) { const pm = playerMarks(no); return {no, marks: new Set(pm.marks), at: pm.at, won: false}; }
function pickCard(no, k = 0) {
  if (k && (!PL.slots.length || PL.slots[0].no === no)) k = 0;
  if (!k && PL.slots[1] && PL.slots[1].no === no) { dropSecond(true); }   // card 2 picked as card 1: just one card
  PL.slots[k] = slotFor(no); store.set(SLOT_KEY[k], no, G.id);
  if (k) PL.cur = 1;
  $('pPick').hidden = true; renderPlayer(false);
}
function dropSecond(quiet) {
  PL.slots.length = Math.min(PL.slots.length, 1); PL.cur = 0; store.del(SLOT_KEY[1], G.id);
  if (!quiet) renderPlayer(false);
}
let pickSlot = 0;
function openPicker(k = 0) {
  pickSlot = k; setPMenu(false);
  const other = PL.slots[k ? 0 : 1];
  $('pPickT').textContent = k ? 'Choose a Second Card' : 'Choose Your Card';
  $('pPickP').textContent = k ? 'Play two cards side by side with your phone held sideways.' : 'Use the number on your printed card or the one the caller gave you, or pick one at random.';
  $('pNums').innerHTML = G.cards.map((_, i) => { const no = i + 1, sel = PL.slots[k] && PL.slots[k].no === no, taken = k && other && other.no === no;
    return '<button type="button" data-no="' + no + '"' + (sel ? ' class="sel"' : '') + (taken ? ' disabled' : '') + '>' + no + '</button>'; }).join('');
  $('pPickX').hidden = !PL.slots.length; $('pPick').hidden = false;
}
// Card Options: Full Screen, a second card, the card title on/off, Clear Marks.
function setPMenu(open) {
  $('pMenu').hidden = !open; $('pMenuBtn').setAttribute('aria-expanded', open); $('pMenuBtn').classList.toggle('on', open);
  if (open) showPFull();
}
function showPFull() {
  const on = !!document.fullscreenElement;
  $('pFull').innerHTML = ic(on ? 'full-exit' : 'full') + '<span>' + (on ? 'Exit Full Screen' : 'Full Screen') + '</span>';
  $('pFull').hidden = !document.fullscreenEnabled;   // iPhone Safari has no full screen for pages
}
// Double tap to unmark: a tap marks; a tapped square that's already marked waits for a second tap,
// so a slip of the finger can't unmark a called square.
let lastTap = null, nudgeT = 0;
function playerTap(k, i) {
  const sl = PL.slots[k]; if (!sl) return;
  if (!sl.marks.has(i)) { sl.marks.add(i); lastTap = null; }
  else if (lastTap && lastTap.k === k && lastTap.i === i && Date.now() - lastTap.t < 450) { sl.marks.delete(i); lastTap = null; }
  else { lastTap = {k, i, t: Date.now()}; $('pNote').classList.add('nudge'); clearTimeout(nudgeT); nudgeT = setTimeout(() => $('pNote').classList.remove('nudge'), 1600); return; }
  savePlayer(k); renderPlayer(true);
}
function startPlayer(id, params) {
  const game = DATA.games.find(g => g.id === id) || (DATA.games.length === 1 ? DATA.games[0] : null);
  document.body.classList.add('player'); $('player').hidden = false;
  if (!game) { $('player').innerHTML = '<div class="p-msg"><h2>That game isn’t here</h2><p>Ask the caller for a new link or QR code.</p></div>'; return; }
  $('player').classList.add('has-card');
  load(game); stopAuto();
  document.title = 'Card — ' + G.title + ' ' + G.subtitle;
  const wins = (params.get('win') || 'line').split(',').filter(w => Object.values(WIN_KEYS).includes(w));
  PL = {slots: [], cur: 0, wins: wins.length ? wins : ['line']};
  const names = Object.fromEntries(WINS.map(w => [w.key, w.says]));
  $('pWin').textContent = 'Win with ' + PL.wins.map(w => names[w]).join(' or ');
  $('pHead').checked = store.get('playerHead');
  const ok = n => n >= 1 && n <= G.cards.length;
  const want = parseInt(params.get('card'), 10), saved = store.get(SLOT_KEY[0], G.id), saved2 = store.get(SLOT_KEY[1], G.id);
  const start = ok(want) ? want : ok(saved) ? saved : 0;
  if (start) { PL.slots[0] = slotFor(start); store.set(SLOT_KEY[0], start, G.id); if (ok(saved2) && saved2 !== start) PL.slots[1] = slotFor(saved2); else store.del(SLOT_KEY[1], G.id); }
  renderPlayer(false);
  if (!start) openPicker(0);
  $('pCards').onclick = e => {
    const b = e.target.closest('button[data-i]'); if (!b) return;
    playerTap(+b.closest('.p-card').dataset.slot, +b.dataset.i);
  };
  // the card buttons: with two cards held upright, tap the other card to show it, the shown one to change it
  [$('pCardBtn'), $('pCardBtn2')].forEach((b, k) => { b.onclick = () => {
    if (PL.slots.length > 1 && !sideways() && PL.cur !== k) { PL.cur = k; renderPlayer(false); return; }
    openPicker(k);
  }; });
  $('pPickX').onclick = () => { $('pPick').hidden = true; };
  $('pNums').onclick = e => { const b = e.target.closest('button[data-no]'); if (b && !b.disabled) pickCard(+b.dataset.no, pickSlot); };
  $('pRandom').onclick = () => {
    const free = G.cards.map((_, i) => i + 1).filter(no => !(pickSlot && PL.slots[0] && PL.slots[0].no === no));
    pickCard(free[Math.floor(Math.random() * free.length)], pickSlot);
  };
  $('pMenuBtn').onclick = () => setPMenu($('pMenu').hidden);
  // a tap outside closes the menu and does nothing else (no square gets marked on the way out)
  let swallowT = 0;
  document.addEventListener('pointerdown', e => { if (!$('pMenu').hidden && !e.target.closest('#pMenu, #pMenuBtn')) { setPMenu(false); swallowT = Date.now(); } });
  document.addEventListener('click', e => { if (swallowT && Date.now() - swallowT < 800 && !e.target.closest('#pMenu, #pMenuBtn')) { swallowT = 0; e.stopPropagation(); e.preventDefault(); } }, true);
  document.addEventListener('keydown', e => { if (e.key !== 'Escape') return;
    if (!$('pPick').hidden && PL.slots.length) { $('pPick').hidden = true; e.preventDefault(); }
    else if (!$('pMenu').hidden) { setPMenu(false); $('pMenuBtn').focus(); e.preventDefault(); } });
  $('pFull').onclick = () => { setPMenu(false);
    try { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); else { const r = document.documentElement.requestFullscreen(); if (r && r.catch) r.catch(() => {}); } } catch (err) {} };
  document.addEventListener('fullscreenchange', () => { showPFull(); requestAnimationFrame(fitPlayer); });
  $('pAdd2').onclick = () => openPicker(1);
  $('pDrop2').onclick = () => { setPMenu(false); dropSecond(); };
  $('pHead').onchange = () => { store.set('playerHead', $('pHead').checked); renderPlayer(false); };
  window.addEventListener('resize', () => { fitPlayer(); });
  let armedClear = null;
  $('pClear').onclick = () => {
    if (!armedClear) { $('pClear').classList.add('armed'); armedClear = setTimeout(() => { armedClear = null; $('pClear').classList.remove('armed'); }, 3000); return; }
    clearTimeout(armedClear); armedClear = null; $('pClear').classList.remove('armed');
    PL.slots.forEach((sl, k) => { sl.marks = new Set(); sl.won = false; savePlayer(k); }); setPMenu(false); renderPlayer(false);
  };
  try { document.fonts.ready.then(() => fitPlayer()); } catch (err) {}   // titles can wrap differently in the real fonts
  showPFull(); updateWakeLock();
}

if (DATA.pwa) {
  $('installWrap').hidden = false;
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost'))
    navigator.serviceWorker.register('sw.js', {updateViaCache: 'none'}).catch(() => {});   // notice a new sw.js at once
  let deferred = null;
  const showInstall = on => { $('installBtn').hidden = !on; };
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferred = e; showInstall(true); });
  window.addEventListener('appinstalled', () => showInstall(false));
  $('installBtn').onclick = async () => { if (!deferred) return; deferred.prompt(); try { await deferred.userChoice; } catch (e) {} deferred = null; showInstall(false); };
}

const PARAMS = new URLSearchParams(location.search);
if (PARAMS.has('play')) startPlayer(PARAMS.get('play'), PARAMS);
else {
if (DATA.library) {
  $('pick').hidden = false;
  const slugs = Object.keys(DATA.themes).filter(s => DATA.games.some(g => g.theme === s));
  $('themeSel').innerHTML = slugs.map(s => '<option value="' + esc(s) + '">' + esc(DATA.themes[s].name) + '</option>').join('');
  $('themeSel').onchange = () => pickTheme($('themeSel').value);
  $('setSel').onchange = () => load(DATA.games.find(g => g.id === $('setSel').value));
  // Which game opens: a link's ?theme=slug or slug/preset (then taken off the address, so a reload
  // keeps what the caller picks next), else the set last used here, else this month's featured game
  // (library/featured.json), else the first set.
  const want = PARAMS.get('theme'), lastId = store.get('last'), F = DATA.featured || {};
  const month = String(new Date().getMonth() + 1);
  const start = (want && linkGame(want)) || DATA.games.find(g => g.id === lastId) ||
    DATA.games.find(g => g.id === ((F.by_month || {})[month] || F.otherwise)) || DATA.games[0];
  if (PARAMS.has('theme')) { const u = new URL(location.href); u.searchParams.delete('theme'); try { history.replaceState(null, '', u.href); } catch (e) {} }
  autoPick = !(want && linkGame(want)) && start.id !== lastId;   // this month's game: not remembered yet
  $('themeSel').value = start.theme; fillSets(start.theme, start.id);
  autoPick = false;
} else {
  $('fixed').hidden = false;
  load(DATA.games[0]);
}
openStage();   // one screen for every device; Full Screen is a button, not a separate mode
}
}
</script>
</body></html>
""",
}

TEMPLATE = source.join(STILL_HERE)
