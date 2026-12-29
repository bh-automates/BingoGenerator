"""Caller app: self-contained HTML that runs a bingo game.

Two flavors, one template (the page's styles, markup and script: the files in src/, joined in
the order src/order.txt gives; this file holds what the build fills in):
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

from .source import join as join_page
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


# The page itself (styles, markup and script) is in src/, one folder per stage. src/order.txt
# lists its files in the order they are joined; the placeholders above are filled in after that.
TEMPLATE = join_page()
