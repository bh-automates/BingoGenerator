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


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>__TITLE__</title>
__HEAD__<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Bitter:wght@900&family=Fira+Sans:wght@500&family=Inter:wght@400;500;600;700;800&family=Lora:ital,wght@0,700;1,400&display=swap">
<style>
:root{--ck:__CK__;--star:__STAR__;color-scheme:light;--ink:#1E1E22;--muted:#6B6872;--line:#E6E3DD;--line2:#F0EEE9;--bg:#F6F5F2;--chip:#F1EFEA;--surface:#FFFFFF;--outer:#C8102E;--inner:#1E7B3A;--inner-deep:var(--inner);--outer-deep:var(--outer);--outer-ink:var(--outer);--subtitle-ink:var(--subtitle);--title:#C8102E;--subtitle:#1E7B3A}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
body{margin:0;font-family:Inter,"Segoe UI",system-ui,sans-serif;color:var(--ink);background:var(--bg)}


.banner{position:relative;max-width:820px;height:190px;margin:0 auto;border-radius:14px;overflow:hidden;border:2px solid var(--line);background:#fff}
.banner .scene{position:absolute;inset:0;width:100%;height:100%}
.banner .words{position:relative;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-shadow:0 0 6px #fff,0 0 12px #fff,0 0 3px #fff}
.banner h1{margin:0;font-family:Lora,Georgia,serif;font-size:42px;line-height:1;color:var(--title)}
.banner .sub{font-family:Lora,Georgia,serif;font-size:24px;color:var(--subtitle-ink);font-weight:700}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:10px 22px;background:#fff;border-bottom:1px solid var(--line)}
.pick{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end;margin-bottom:8px}
/* Game Setup: theme gallery, then the chosen theme's sets (style cards, or style rows with picture-count chips) */
#pick{display:block}#pick[hidden]{display:none}
.gal-h{font-size:14px;font-weight:700;color:var(--sink,#333);margin:2px 0 6px}
.gal{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:10px}
.gtile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:8px 4px;border-radius:12px;border:1.5px solid var(--sline,#ddd);background:var(--sface,#fff);color:var(--sink,#222);font:inherit;cursor:pointer;min-height:92px}
.gtile b{font-size:13px;line-height:1.15;text-align:center}.gtile span:last-child{font-size:11px;color:var(--smuted,#777)}
.gth{display:inline-grid;place-items:center;line-height:0;flex:none;width:40px;height:40px}.gth svg{width:100%!important;height:100%!important}
.gtile[aria-pressed="true"],.gcard[aria-pressed="true"]{border-color:var(--inner);box-shadow:inset 0 0 0 1.5px var(--inner);background:color-mix(in srgb,var(--inner) 8%,var(--sface,#fff))}
.setbox{border:1.5px solid var(--inner);border-radius:14px;padding:4px 12px;margin-bottom:8px}
.setbox .note{margin:2px 0 8px}
.glink{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:8px 0}.glink[hidden]{display:none}.glink .note{margin:0;font-size:13px}
.gone{display:flex;align-items:center;gap:10px;padding:10px 0}.gone b,.gcard b,.gsrow .gsn b{display:block;font-size:15px;color:var(--sink,#222)}
.gone small,.gcard small,.gsrow .gsn small{display:block;font-size:12px;color:var(--smuted,#777);line-height:1.25}
.gone .ok{width:26px;height:26px;border-radius:50%;background:color-mix(in srgb,var(--inner) 18%,var(--sface,#fff));border:1.5px solid var(--inner);color:var(--sink,#222);display:grid;place-items:center;flex:none}.gone .ok svg{width:16px;height:16px}
.gcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:8px;padding:10px 0}
.gcard{display:flex;flex-direction:column;align-items:flex-start;gap:2px;text-align:left;padding:10px;border-radius:12px;border:1.5px solid var(--sline,#ddd);background:var(--sface,#fff);font:inherit;cursor:pointer}
.gtag{display:inline-block;font-size:10px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:var(--smuted,#666);border:1px solid var(--sline,#ccc);border-radius:6px;padding:0 4px;margin-left:4px;vertical-align:middle}
.gcard i{font-style:normal;font-size:12px;font-weight:700;color:var(--smuted,#555);margin-top:4px}
.gsrow{display:flex;flex-direction:column;gap:6px;padding:10px 0;border-top:1px solid var(--sline,#e3e0da)}.gsrow:first-child{border-top:0}
.gchips{display:flex;flex-wrap:wrap;gap:6px}
.gchip{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:58px;height:50px;border-radius:12px;border:1.5px solid var(--sline,#ddd);background:var(--sface,#fff);color:var(--sink,#222);font:inherit;cursor:pointer;padding:0 6px}
.gchip b{font-size:18px;line-height:1}.gchip small{font-size:11px;color:var(--smuted,#777);font-weight:600}
.gchip[aria-pressed="true"]{border-color:var(--inner);box-shadow:inset 0 0 0 1.5px var(--inner);background:color-mix(in srgb,var(--inner) 14%,var(--sface,#fff))}
.gchip[aria-pressed="true"] small{color:var(--sink,#222)}
@media (hover:hover){.gtile:hover,.gcard:hover,.gchip:hover{border-color:var(--inner)}}
.pick select{max-width:100%}.pick .field{min-width:0;flex:1 1 140px}.pick .field:last-child{flex:2 1 220px}
.print h2 + .btns{margin-top:6px}
.field{display:flex;flex-direction:column;gap:3px}
.field .lbl{font-size:12px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.field .val{font-size:15px;font-weight:600;min-height:44px;display:flex;align-items:center}
.info{position:relative;background:#f3f3f7;border-bottom:1px solid var(--line);padding:16px 64px 16px 22px}
.info .closex{position:absolute;top:12px;right:14px}
.info-in{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px;max-width:1240px;align-items:start}
.make ol{margin:6px 0 8px;padding-left:22px}
.make details{border-top:1px solid var(--line);padding:8px 0}
.make a{color:var(--inner-deep);font-weight:600}
.make code{font-size:13px;background:#f1f1f5;padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
.about .src a{color:var(--inner-deep);font-weight:600}

.btn.on{background:#fff4d9;border-color:#b07800;color:#6e4b00}
.print .btns{display:flex;flex-direction:column;gap:8px;margin-top:6px}
.print a.btn{justify-content:flex-start;text-align:left;gap:12px;padding:10px 14px}
.print a.btn .i{width:22px;height:22px;color:var(--inner)}
.print a.btn small{display:block;font-weight:500;color:var(--muted);font-size:13px}
.print .folder{display:inline-flex;align-items:center;gap:6px;margin-top:10px;font-size:14px;color:var(--inner-deep);font-weight:600}
.print .note{font-size:13px;color:var(--muted);margin-top:8px}
.bar .count{margin-left:auto;font-weight:600;color:var(--muted)}
.pick select{width:100%;font:inherit;font-size:15px;color:var(--ink);background:#fff;border:1.5px solid #c6c6d0;border-radius:8px;padding:7px 10px;min-height:44px}

.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px}





.i{width:1.15em;height:1.15em;flex:0 0 auto;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
/* Buttons: one filled primary action, outlined secondary, quiet ghost */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;font:inherit;font-size:15px;font-weight:600;color:var(--ink);background:#fff;border:1.5px solid #c6c6d0;border-radius:10px;padding:9px 14px;cursor:pointer;min-height:44px;text-decoration:none;line-height:1.2;transition:background .15s,border-color .15s,color .15s}
@media (hover:hover){.btn:hover{background:#f4f4f7;border-color:#8b8b97}}
.btn:active{transform:translateY(1px)}
.btn.primary{background:var(--inner-deep);border-color:var(--inner-deep);color:#fff;font-size:19px;font-weight:700;width:100%;padding:14px;box-shadow:0 3px 0 color-mix(in srgb,var(--inner-deep) 65%,black)}
@media (hover:hover){.btn.primary:hover{background:color-mix(in srgb,var(--inner-deep) 88%,white);border-color:var(--inner-deep)}}
.btn.primary:active{box-shadow:0 1px 0 color-mix(in srgb,var(--inner-deep) 65%,black);transform:translateY(2px)}
.btn.ghost{background:transparent;border-color:transparent;color:var(--muted)}
@media (hover:hover){.btn.ghost:hover{background:#ececf1;color:var(--ink)}}
.btn.warn{color:var(--outer);border-color:color-mix(in srgb,var(--outer) 40%,white)}
.rl{display:inline-grid}.rl > span{grid-area:1/1;text-align:center}
#reset .rb,#reset.armed .ra,#pClear .rb,#pClear.armed .ra,#wipeBtn .rb,#wipeBtn.armed .ra{visibility:hidden}#reset.armed .rb,#pClear.armed .rb,#wipeBtn.armed .rb{visibility:visible}
#reset.armed{background:var(--outer-deep);border-color:var(--outer-deep);color:#fff}
/* Pause button: hover shows what a click will do - red to pause, green to resume */
@media (hover:hover){
  .pausebtn:not(:disabled):not(.on):hover{background:#fdeaea;border-color:#c62828;color:#b71c1c}
  .pausebtn.on:not(:disabled):hover{background:#e6f4e8;border-color:#2e7d32;color:#1b5e20}
}
@media (hover:hover){.btn.warn:hover{background:color-mix(in srgb,var(--outer) 7%,white);border-color:var(--outer)}}
.btn.round{width:40px;height:40px;min-height:40px;padding:0;border-radius:999px}
.btn:disabled,.btn:disabled:hover{opacity:.4;cursor:default;background:#fff;border-color:#c6c6d0;transform:none}
.btn:focus-visible,select:focus-visible,input:focus-visible,.tile:focus-visible{outline:3px solid var(--inner);outline-offset:2px}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:12px}
.row label{font-size:15px;display:flex;align-items:center;gap:6px}
input[type=range]{width:110px;accent-color:var(--inner)}
input[type=checkbox]{width:18px;height:18px;accent-color:var(--inner)}
.history{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;max-height:150px;overflow:auto}
.history span{font-size:13px;border-radius:999px;padding:3px 9px;background:#f1f1f5}
.history span b{font-family:Bitter,Georgia,serif}
h2{font-size:15px;margin:16px 0 4px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.board{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.col{border:2px solid var(--c);border-radius:12px;overflow:hidden;background:#fff}
.col .h{background:var(--c);color:#fff;font-family:Bitter,Georgia,serif;font-weight:900;font-size:30px;text-align:center;line-height:1.3}
.tile{display:flex;align-items:center;gap:8px;padding:6px 8px;border-top:1px solid var(--line);cursor:pointer;position:relative;user-select:none}
.tile svg{width:46px;height:46px;flex:0 0 auto}
.tile .n{font-size:14px;font-weight:500;line-height:1.15}
.tile.on{background:color-mix(in srgb,var(--c) 16%,white)}
/* called: a round check badge on the picture's corner (keeps names readable) */
.tile.on::before{content:"";position:absolute;left:40px;top:calc(50% + 5px);width:20px;height:20px;border-radius:50%;background:var(--c);box-shadow:0 0 0 2px #fff}
.tile.on::after{content:"";position:absolute;left:44px;top:calc(50% + 9px);width:12px;height:12px;background:#fff;-webkit-mask:var(--ck) center/contain no-repeat;mask:var(--ck) center/contain no-repeat}
.tile.last{outline:3px solid var(--c);outline-offset:-3px}
.checker input[type=number]{font:inherit;color:var(--ink);background:#fff;width:90px;padding:8px;border:2px solid var(--ink);border-radius:8px;min-height:44px}
.mini{display:grid;grid-template-columns:repeat(5,1fr);margin-top:10px;border:2px solid var(--ink);max-width:340px}
.mini div{aspect-ratio:1;overflow:hidden;min-width:0;border:1px solid #bbb;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:9px;text-align:center;padding:2px}
.mini div svg{width:62%;height:62%}
.mini.nolabels div svg{width:84%;height:84%}
.mini .lh{aspect-ratio:auto;font-family:Bitter,Georgia,serif;font-weight:900;font-size:18px;color:#fff;border:none;padding:2px 0}
.mini .hit{background:color-mix(in srgb,var(--inner) 22%,white)}
.mini .win{background:color-mix(in srgb,var(--outer) 30%,white)}
.mini .free{font-weight:800;color:var(--inner-deep);font-size:12px}
.verdict{font-weight:700;margin-top:8px;min-height:22px;display:flex;gap:6px;align-items:flex-start}
.verdict .i{width:20px;height:20px;margin-top:1px}
.wins label{font-size:15px;display:flex;align-items:center;gap:8px;min-height:32px}
.wins small{color:var(--muted);font-size:13px}
.pat{width:22px;height:22px;flex:0 0 auto}.pat rect{fill:#dcdce4}.pat rect.on{fill:var(--outer)}
.stage .s-fact{max-width:min(900px,92%);margin:1.2vh auto 0;font-size:clamp(15px,1.7vw,28px);line-height:1.3;color:var(--muted);font-weight:500;text-wrap:balance}
@media (orientation:landscape) and (max-height:520px){.stage .s-fact{font-size:13px;margin-top:2px}}






.star{content:"";display:inline-block;width:10px;height:10px;margin-left:3px;vertical-align:0;background:currentColor;-webkit-mask:var(--star) center/contain no-repeat;mask:var(--star) center/contain no-repeat}

@keyframes flash{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}


/* collapsible sections (triangle) */
.tog{font:inherit;color:inherit;letter-spacing:inherit;text-transform:inherit;background:none;border:0;padding:2px 4px 2px 0;margin:0;cursor:pointer;display:inline-flex;align-items:center;gap:6px;min-height:28px;border-radius:6px}
@media (hover:hover){.tog:hover{color:var(--ink)}}
.tog .tri{width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;border-top:6px solid currentColor;transition:transform .15s}
.tog[aria-expanded=false] .tri{transform:rotate(-90deg)}




.secbody .row:first-child{margin-top:4px}


.btn.iconbtn{width:52px;padding:0;flex:0 0 auto}
.btn.iconbtn .i{width:22px;height:22px}
.sublbl{font-size:12px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:6px 0 2px}
.wins{display:flex;flex-direction:column;gap:2px}
.wins label{font-size:15px;display:flex;align-items:center;gap:8px;min-height:32px}
.wins small{color:var(--muted);font-size:13px}
.presenter-only{display:none!important}   /* beats .optline's display:flex */
.s-drawer .presenter-only{display:flex!important}
.s-drawer .d-players{margin-top:10px}
/* auto-call countdown */
.countdown{margin-top:10px;font-size:13px;font-weight:600;color:var(--muted);text-align:left}
.countdown .track{height:6px;border-radius:99px;background:#ececf1;overflow:hidden;margin-bottom:4px}
.countdown .fill{height:100%;width:0;background:var(--inner);border-radius:99px}
.countdown.paused .fill{background:#c9a24a}
/* winners log */







/* new-winner banner */
.toast{position:fixed;left:50%;top:16px;transform:translate(-50%,calc(-100% - 40px));z-index:200;display:flex;align-items:center;gap:10px;background:color-mix(in srgb,var(--outer) 62%,transparent);pointer-events:none;color:#fff;font-weight:700;font-size:18px;padding:12px 18px;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.25);transition:transform .35s ease,visibility 0s linear .35s;max-width:calc(100vw - 24px);visibility:hidden}
.toast.show{transform:translate(-50%,0);visibility:visible;transition:transform .35s ease}
.toast .i{width:24px;height:24px}
/* presenter mode (TV / projector) */
.stage{position:fixed;inset:0;z-index:100;background:#fff;display:grid;grid-template-rows:auto 1fr auto auto;overflow:hidden}
.stage .s-top{position:relative;height:clamp(72px,12vh,130px);border-bottom:3px solid var(--outer);background:linear-gradient(180deg,color-mix(in srgb,var(--inner) 9%,white),#fff)}
.stage .s-top .scene{position:absolute;inset:0;width:100%;height:100%}
.stage .s-top .words{position:relative;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;text-shadow:0 0 6px #fff,0 0 12px #fff;padding:0 200px}
.stage .s-top .ttl{display:flex;align-items:baseline;justify-content:center;gap:16px;flex-wrap:wrap}
.stage .s-hcount{display:none;font-size:14px;font-weight:700;color:var(--muted);text-shadow:none}
.stage .s-hcount .bingos{color:var(--outer);font:inherit;color:var(--outer)}
.stage .s-tools{position:absolute;right:2vw;top:50%;transform:translateY(-50%);display:flex;gap:6px;align-items:center}
.stage .s-top h1{margin:0;font-family:Lora,Georgia,serif;font-size:clamp(26px,4vw,52px);color:var(--title)}
.stage .s-top span{font-family:Lora,Georgia,serif;font-weight:700;font-size:clamp(18px,2.6vw,34px);color:var(--subtitle-ink)}
.stage .s-main{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,26vw);gap:2vw;padding:2vh 3vw;min-height:0}
.stage .s-now{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:0;text-align:center}
.stage .s-now svg{width:min(48vh,40vw);height:min(48vh,40vw)}
.stage .s-call{font-weight:700;font-size:clamp(34px,5.6vw,92px);text-wrap:balance;line-height:1.05;margin-top:1vh}
.stage .s-call b{font-family:Bitter,Georgia,serif;font-weight:900;margin-right:.25em}
.stage .s-wait{font-size:clamp(28px,4vw,60px);color:var(--muted);font-weight:600}
.stage .s-side{display:flex;flex-direction:column;gap:1.2vh;min-height:0;overflow:hidden}





.stage .s-bar{display:flex;align-items:center;gap:12px;padding:12px 3vw;border-top:1px solid var(--line);background:#fafafb}
.stage .s-bar .btn.primary{width:auto;min-width:220px}
.stage .s-bar .countdown{flex:1;margin:0;max-width:420px}
.stage .s-bar .btn.iconbtn{width:56px}
#sCtl[aria-expanded=true]{background:var(--ink);border-color:var(--ink);color:#fff}
#sCtl[aria-expanded=true] .lbl{color:#fff}
.stage .s-top{z-index:6}
/* while presenting, the "Called ... Undo" banner sits above the presenter's button bar */
body.presenting .snack{bottom:calc(var(--sbar,70px) + 14px)}
/* Controls drawer: Call Settings and Game Settings */
/* controls drawer: drops down from the header and floats OVER the content (keeps the panel's full height) */
.s-drawer{position:absolute;z-index:5;top:var(--stop,110px);right:2vw;width:min(780px,96vw);max-height:calc(100% - var(--stop,110px) - 90px);overflow:auto;
  background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 40px rgba(0,0,0,.22);padding:14px 52px 16px 18px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px 26px}
.s-drawer .dx{position:absolute;top:8px;right:8px}
.s-drawer h3{margin:0 0 6px;font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.s-drawer label{font-size:15px;display:flex;align-items:center;gap:6px}
.s-drawer .row{margin-top:8px}
.s-drawer .voice{margin-top:8px}
/* presenter side panel: all-cards status or winners */
.s-seg{display:flex;border:1.5px solid #c6c6d0;border-radius:10px;overflow:hidden;align-self:flex-start;max-width:100%}
.s-seg button{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}
.s-seg button{white-space:nowrap;font:inherit;font-size:clamp(13px,1.1vw,16px);font-weight:600;color:var(--muted);background:#fff;border:0;padding:7px 14px;cursor:pointer;min-height:38px}
.s-seg button + button{border-left:1.5px solid #c6c6d0}
.s-seg button[aria-pressed=true]{background:var(--ink);color:#fff}
.s-status{flex:1 1 0;min-height:0;overflow:hidden}
.s-status.scroll{overflow:auto}
.s-seg button.eye{padding:7px 10px;display:inline-flex;align-items:center}
.s-seg button.eye .i{width:18px;height:18px}
.s-seg button.eye[aria-pressed=true]{background:#fff;color:var(--ink)}
.s-seg button.eye[aria-pressed=false]{background:#f1f1f5;color:var(--muted)}
/* All cards: sized by script to fill the panel exactly (no scrollbar) */
.s-cg{display:grid;gap:5px;align-content:start}
.s-cg div{display:flex;align-items:center;justify-content:center;font-weight:700;border:1.5px solid #d4d4dc;border-radius:7px;color:var(--ink);background:#fff;line-height:1}
/* Called: a mini master board, also sized to fit */
.s-mb{display:grid;gap:4px;align-content:start}
.s-mb .h{color:#fff;font-family:Bitter,Georgia,serif;font-weight:900;text-align:center;border-radius:6px;display:flex;align-items:center;justify-content:center}
.s-mb .t{position:relative;border-radius:7px;display:flex;align-items:center;justify-content:center;background:#fff;border:1px solid #e6e6ec}
.s-mb .t svg{width:82%;height:82%}
.s-mb .t.on{background:color-mix(in srgb,var(--c) 18%,white);border-color:color-mix(in srgb,var(--c) 45%,white)}
.s-mb .t.on::before{content:"";position:absolute;right:2px;bottom:2px;width:36%;height:36%;max-width:20px;max-height:20px;border-radius:50%;background:var(--c);box-shadow:0 0 0 1.5px #fff}
.s-mb .t.on::after{content:"";position:absolute;right:calc(2px + min(36%,20px) * .2);bottom:calc(2px + min(36%,20px) * .2);width:calc(min(36%,20px) * .6);height:calc(min(36%,20px) * .6);background:#fff;-webkit-mask:var(--ck) center/contain no-repeat;mask:var(--ck) center/contain no-repeat}
.s-mb .t:not(.on) svg{opacity:.45;filter:grayscale(.5)}
.s-cg div.win{background:var(--outer-deep);border-color:var(--outer-deep);color:#fff}
.s-cg div.win::after{content:"";display:inline-block;width:9px;height:9px;margin-left:2px;background:currentColor;-webkit-mask:var(--star) center/contain no-repeat;mask:var(--star) center/contain no-repeat}
.s-note{font-size:clamp(13px,1.1vw,16px);color:var(--smuted,var(--muted));margin:6px 0 0;font-weight:600}

/* while the status panel is showing, "Last called" is compact (3 items) to give it room */




.s-wl{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:5px}
.s-wl li{display:flex;align-items:center;gap:10px;background:#f6f6f9;border-radius:10px;padding:7px 10px;font-size:clamp(14px,1.3vw,20px)}
.s-wl .callno{font-weight:700;color:var(--muted);font-size:.8em;min-width:4.6em}
.s-wl .card{font-weight:700;color:var(--outer-ink)}
.s-wl .tie{margin-left:auto;font-size:.7em;font-weight:700;color:#6e4b00;background:#fff4d9;border:1px solid #e8c879;border-radius:99px;padding:1px 7px}
/* Presenter adapts to the screen's shape automatically (also when a phone/tablet is rotated). */
@media (orientation:portrait){
  .stage .s-main{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);gap:2vh;padding:2vh 4vw}
  .stage .s-now svg{width:min(34vh,72vw);height:min(34vh,72vw)}
  .stage .s-call{font-size:clamp(30px,8.5vw,84px)}
  .stage .s-side{border-top:1px solid var(--line);padding-top:1.5vh}
  
  
  
  .stage .s-bar{flex-wrap:wrap;gap:8px 10px;padding:10px 4vw calc(10px + env(safe-area-inset-bottom))}
  .stage .s-bar .btn.primary{flex:1 1 auto;min-width:0}
  .stage .s-bar .countdown{flex:1 1 100%;min-width:0;max-width:none;order:3}
  .stage .s-bar .countdown .cdText{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
  .stage .s-top{height:auto;min-height:clamp(64px,9vh,120px);padding:6px 0}
  .stage .s-top .words{padding:0 120px}
  .stage .s-hcount{display:block}
  
  .stage .s-drawer{right:2vw;left:2vw;width:auto}
  .stage.view-board .s-now svg{width:min(24vh,56vw);height:min(24vh,56vw)}   /* Called board needs the room */
  .stage.view-board .s-call{font-size:clamp(26px,7vw,72px)}
  .stage.status-on .s-fact{font-size:13px;margin-top:4px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}   /* keep the panel's height */
}
@media (orientation:portrait) and (max-width:520px){
  .stage .lbl{display:none}            /* icon-only Controls / Exit on phones */
  .stage .s-tools .btn{padding:8px 10px;min-height:40px}
  .stage .s-top .words{padding:0 116px 0 12px;align-items:flex-start}
  .stage .s-hcount{font-size:12px;line-height:1.3}
  .stage .s-top .ttl{justify-content:flex-start}
  .stage .s-top h1{font-size:24px}.stage .s-top .ttl span{font-size:16px}
}
@media (orientation:landscape) and (max-height:520px){   /* phone on its side: every pixel of height counts */
  .stage .s-top{height:52px}
  .stage .s-tools .btn{min-height:38px;padding:5px 10px}
  .stage .s-top h1{font-size:24px}.stage .s-top span{font-size:17px}
  .stage .s-main{padding:1vh 3vw;gap:2vw;grid-template-columns:minmax(0,1fr) minmax(270px,36vw)}
  .stage .s-now svg{width:min(42vh,30vw);height:min(42vh,30vw)}
  .stage .s-call{font-size:clamp(26px,4.6vw,48px);margin-top:0}
  .stage .s-bar{padding:6px 3vw calc(6px + env(safe-area-inset-bottom));gap:8px}
  .stage .s-bar .btn{min-height:40px;padding:6px 12px}
  .stage .s-bar .btn.primary{min-width:160px;padding:8px 14px;font-size:17px}
  .s-seg button{padding:5px 8px;min-height:32px;font-size:12px}
  .stage .s-drawer{padding-top:8px;padding-bottom:8px}
  .stage .s-hcount{display:block;font-size:12px}   /* count moves up into the header */
  .stage .s-top .words{gap:0}
  
  .stage .s-side{gap:6px}
}
/* Presenter, landscape: the status panel runs the full height on the right and the call controls sit
   under the picture on the left (not a full-width bottom bar), to give the panel more height. */
@media (orientation:landscape){
  .stage{grid-template-columns:minmax(0,1fr) var(--sidew,minmax(220px,26vw));grid-template-rows:auto minmax(0,1fr) auto;column-gap:2vw}
  .stage .s-top{grid-column:1/-1}
  .stage .s-main{display:contents}
  .stage .s-now{grid-column:1;grid-row:2;padding:2vh 0 0 3vw;min-height:0}
  .stage .s-side{grid-column:2;grid-row:2/4;padding:2vh 3vw 2vh 0;min-height:0}
  .stage .s-bar{grid-column:1;grid-row:3;border-top:0;background:none;justify-content:center;padding:1vh 0 2vh 3vw}
  .stage .s-bar .countdown{max-width:340px}
  body.presenting .toast,body.presenting .snack{left:12px;right:auto;bottom:auto!important;max-width:min(420px,45vw);font-size:16px;padding:8px 14px;gap:8px;border-radius:12px;pointer-events:none;box-shadow:0 6px 18px rgba(0,0,0,.18)}
  body.presenting .snack{top:calc(var(--stop,70px) + 8px);transform:translateX(calc(-100% - 30px));background:rgba(30,30,30,.55)}
  body.presenting .toast{top:calc(var(--stop,70px) + 58px);transform:translateX(calc(-100% - 30px));background:color-mix(in srgb,var(--outer) 62%,transparent)}
  body.presenting .snack.show,body.presenting .toast.show{transform:translateX(0)}
  body.presenting .toast .i{width:18px;height:18px;flex:0 0 auto}
}
@media (orientation:landscape) and (max-height:520px){.stage{--sidew:minmax(270px,36vw)}.stage .s-now{padding-top:1vh}.stage .s-bar{padding:4px 0 6px 3vw}}
/* 1. picture chips in "Called so far" */


.history span{display:inline-flex;align-items:center;gap:5px;padding:2px 9px 2px 3px}
.history span svg{width:22px;height:22px;flex:0 0 auto}
/* 2. undo snackbar */
.snack{position:fixed;left:50%;bottom:20px;transform:translate(-50%,calc(100% + 40px));z-index:210;display:flex;align-items:center;gap:14px;background:rgba(30,30,30,.55);color:#fff;font-size:15px;padding:10px 16px;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.25);visibility:hidden;pointer-events:none;transition:transform .3s ease,visibility 0s linear .3s;max-width:calc(100vw - 24px)}
.snack.show{transform:translate(-50%,0);visibility:visible;transition:transform .3s ease}
.snack b{font-family:Bitter,Georgia,serif}
@media (hover:none) and (pointer:coarse),(max-width:600px){#sHelp{display:none!important}}   /* keyboard shortcuts: laptops and desktops only */



/* presenter: a card's bingo map pops up over the screen */
.s-card{position:absolute;inset:0;z-index:8;background:rgba(20,20,30,.35);display:flex;align-items:center;justify-content:center;padding:2vh 2vw}
.s-card-in{position:relative;background:#fff;border-radius:16px;box-shadow:0 18px 40px rgba(0,0,0,.25);padding:14px 18px 16px;max-height:100%;overflow:auto;display:flex;flex-direction:column;align-items:center}
.s-card-in h3{margin:0 44px 4px;font-size:clamp(18px,2.2vw,28px);color:var(--ink)}
.s-card-in .closex{position:absolute;top:8px;right:8px}
.s-card .mini{width:min(62vh,86vw);max-width:none;margin-top:6px}
.s-card .mini div{font-size:clamp(9px,1.3vh,14px)}
.s-card .mini .lh{font-size:clamp(18px,3vh,32px)}
.s-card .verdict{font-size:clamp(15px,1.6vw,22px);justify-content:center;text-align:center}
@media (orientation:landscape) and (max-height:520px){.s-card .mini{width:min(56vh,60vw)}.s-card .mini div{font-size:8px}.s-card .mini div svg{width:72%;height:72%}.s-card .mini.nolabels div svg{width:86%;height:86%}}
.s-cg div[data-no],.s-wl li[data-no]{cursor:pointer}
/* Called board with many pictures per letter: in landscape the board takes half the screen */
@media (orientation:landscape){
  .stage.wide-board{--sidew:minmax(0,48vw)!important}
  .stage.wide-board.wider-board{--sidew:minmax(0,60vw)!important}
  .stage.wide-board .s-now svg{width:min(40vh,26vw);height:min(40vh,26vw)}
  .stage.wide-board .s-call{font-size:clamp(24px,3.6vw,64px)}
}
.s-mb .t{cursor:pointer}
.s-mb2{display:flex;align-items:flex-start}
.s-tip{position:fixed;z-index:9;pointer-events:none;background:rgba(30,30,30,.85);color:#fff;font-weight:700;font-size:15px;padding:5px 10px;border-radius:8px;white-space:nowrap;transform:translate(-50%,calc(-100% - 6px));box-shadow:0 4px 12px rgba(0,0,0,.2)}
.s-tip b{font-family:Bitter,Georgia,serif;font-weight:900;margin-right:4px}
@media (hover:hover){.s-cg div[data-no]:hover{border-color:var(--ink)}}
.toast,.snack{text-shadow:0 1px 2px rgba(0,0,0,.45)}
/* portrait (phones, tablets upright): the bingo banner sits top left and the "Called" note top right,
   both see-through so the screen behind stays visible; Undo lives next to Call next instead */
@media (orientation:portrait){
  .toast{left:10px;top:10px;transform:translateY(calc(-100% - 30px));max-width:calc(50vw - 15px);font-size:15px;padding:8px 12px;gap:8px;border-radius:12px;
    background:color-mix(in srgb,var(--outer) 62%,transparent);box-shadow:0 6px 18px rgba(0,0,0,.18)}
  .toast.show{transform:translateY(0)}
  .toast .i{width:18px;height:18px;flex:0 0 auto}
  .snack,body.presenting .snack{left:auto;right:10px;top:10px;bottom:auto!important;transform:translateY(calc(-100% - 30px));max-width:calc(50vw - 15px);
    font-size:14px;padding:8px 12px;background:rgba(30,30,30,.55);box-shadow:0 6px 18px rgba(0,0,0,.18)}
  .snack.show,body.presenting .snack.show{transform:translateY(0)}
  .toast,.snack{pointer-events:none}
  body.presenting .toast,body.presenting .snack{top:calc(var(--stop,70px) + 8px)}   /* under the presenter header, clear of Controls / Exit */
}
/* 3. keyboard help */
.help{position:fixed;inset:0;z-index:220;background:rgba(20,20,28,.45);display:flex;align-items:center;justify-content:center;padding:16px}
.help .card{background:#fff;border-radius:16px;padding:20px 22px;max-width:420px;width:100%;box-shadow:0 20px 50px rgba(0,0,0,.3);position:relative}
.help h3{margin:0 0 10px;font-size:18px}
.help table{width:100%;border-collapse:collapse;font-size:15px}
.help td{padding:7px 0;border-top:1px solid var(--line)}
.help kbd{display:inline-block;min-width:30px;text-align:center;font:600 13px/1 Inter,system-ui,sans-serif;background:#f3f3f7;border:1px solid #cfcfd8;border-bottom-width:2px;border-radius:6px;padding:5px 7px}
.help .closex{position:absolute;top:10px;right:10px}
/* 4. voice settings */
.voice{margin-top:8px;border:1px solid var(--line);border-radius:10px;padding:10px 12px;text-align:left;display:flex;flex-direction:column;gap:8px;background:#fafafb}
.voice label{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:600;color:var(--muted)}
.voice select{font:inherit;font-size:14px;color:var(--ink);background:#fff;border:1.5px solid #c6c6d0;border-radius:8px;padding:7px 8px;min-height:40px;max-width:100%}
.voice .rng{display:flex;align-items:center;gap:8px}
.voice .rng input{flex:1;width:auto}
.voice .rng span{min-width:44px;font-weight:600;color:var(--ink);font-size:13px;text-align:right}
.btn.sm{min-height:36px;padding:6px 10px;font-size:14px}
/* 6. screen-reader-only text */
.sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
/* 7. phone: sticky call bar */

@keyframes pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}
.pop{animation:pop .35s ease-out}
@media (prefers-reduced-motion:reduce){.pop{animation:none}}
@media (max-width:600px){
  body{padding-bottom:84px}
  .bar{padding:10px 14px;justify-content:flex-end}.bar .count{display:none!important}
  
  
  
  
  
  
  .snack{bottom:92px}
  .board{gap:6px}.col .h{font-size:22px}
  .tile{flex-direction:column;gap:2px;padding:6px 2px 5px;text-align:center}
  .tile svg{width:36px!important;height:36px!important}
  .tile .n{font-size:10px!important;line-height:1.1;hyphens:auto;-webkit-hyphens:auto;overflow-wrap:anywhere}
  .tile.on::before{left:calc(50% + 6px)!important;top:28px!important;width:16px!important;height:16px!important}
  .tile.on::after{left:calc(50% + 9px)!important;top:31px!important;width:10px!important;height:10px!important}
}
@media (max-width:900px){.tile .n{font-size:11px}.tile svg{width:32px;height:32px}.tile.on::before{left:28px;top:calc(50% + 1px);width:16px;height:16px}.tile.on::after{left:31px;top:calc(50% + 4px);width:10px;height:10px}.banner{height:150px}.banner h1{font-size:32px}}
/* ---------- Player cards: a player's own card on their phone (?play=<set id>) ---------- */
body.player .bar,body.player #info,body.player .snack{display:none!important}
body.player{background:#f3f3f7;padding:0}
section.player{max-width:560px;margin:0 auto;padding:10px 10px calc(16px + env(safe-area-inset-bottom))}   /* not body.player */
.p-top{display:flex;align-items:center;gap:8px;margin-bottom:8px}
.p-top .p-win{flex:1;font-size:13px;color:var(--muted);font-weight:600;text-align:center}
#pClear.armed{background:var(--outer-deep);border-color:var(--outer-deep);color:#fff}
.p-card{container-type:inline-size}
.pc{position:relative;background:#fff;border:3px solid var(--fo);border-radius:14px;outline:2px solid var(--fi);outline-offset:-8px;padding:3.2cqw 3.6cqw 2.4cqw;overflow:hidden;display:flex;flex-direction:column;align-items:center}
.pc > svg.scene{position:absolute;top:6px;left:6px;width:calc(100% - 12px);height:34cqw;z-index:0;border-radius:8px 8px 0 0}
.pc-top{position:relative;z-index:1;text-align:center;min-height:16cqw;display:flex;flex-direction:column;justify-content:center;text-shadow:0 0 6px #fff,0 0 12px #fff}
.pc.scened .pc-top{min-height:24cqw}
.pc-ttl{font-weight:700;font-size:9cqw;line-height:1}.pc-ttl2{font-weight:700;font-size:6cqw;line-height:1.15}
.pc-letters{position:relative;z-index:1;display:grid;grid-template-columns:repeat(5,1fr);gap:1.2cqw;width:100%;margin:2cqw 0 1.6cqw}
.pc-lt{background:#fff;border:0.8cqw solid;border-radius:1.6cqw;font-family:Bitter,Georgia,serif;font-weight:900;font-size:9cqw;line-height:1.25;text-align:center}
.pc-grid{position:relative;z-index:1;display:grid;grid-template-columns:repeat(5,1fr);width:100%;border:2px solid #2b2b2b;background:#fff}
.pc-cell{position:relative;aspect-ratio:1;border:1px solid #2b2b2b;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0.6cqw;overflow:hidden;font:inherit;color:var(--ink);cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation}
.pc-cell svg{width:68%;height:68%;flex:0 0 auto}
.pc.nolabels .pc-cell svg{width:84%;height:84%}
.pc-nm{font-family:'Fira Sans',Poppins,sans-serif;font-weight:500;font-size:2.35cqw;line-height:1.02;text-align:center;width:100%;overflow-wrap:anywhere}
.pc-free{cursor:default}
.pc-free .fr{font-family:'Archivo Black',Poppins,sans-serif;font-weight:900;font-size:4.6cqw;line-height:1}
.pc-free .fs{font-size:3.2cqw;line-height:1;text-align:center;margin-top:0.4cqw}
.pc-cell.on{background:color-mix(in srgb,var(--c) 20%,white)}
.pc-cell.on::before{content:"";position:absolute;right:4%;top:4%;width:26%;height:26%;border-radius:50%;background:var(--c);box-shadow:0 0 0 2px #fff}
.pc-cell.on::after{content:"";position:absolute;right:calc(4% + 5%);top:calc(4% + 5%);width:16%;height:16%;background:#fff;-webkit-mask:var(--ck) center/contain no-repeat;mask:var(--ck) center/contain no-repeat}
.pc-cell.win{background:color-mix(in srgb,var(--fo) 32%,white);box-shadow:inset 0 0 0 3px var(--fo)}
.pc-foot{position:relative;z-index:1;align-self:flex-end;font-size:3cqw;color:#777;margin-top:1.4cqw}
.p-bingo{margin-top:10px;background:var(--outer-deep);color:#fff;border-radius:12px;padding:12px 14px;text-align:center;font-weight:700;font-size:20px;line-height:1.25;animation:pop .35s ease-out}
.p-bingo small{display:block;font-size:14px;font-weight:600;opacity:.9;margin-top:2px}
.p-note{font-size:13px;color:var(--muted);text-align:center;margin:10px 4px 0}
.p-pick{position:fixed;inset:0;z-index:230;background:rgba(20,20,28,.45);display:flex;align-items:center;justify-content:center;padding:14px}
.p-pick-in{background:#fff;border-radius:16px;padding:18px;max-width:440px;width:100%;max-height:100%;overflow:auto;box-shadow:0 18px 40px rgba(0,0,0,.25)}
.p-pick-in h2{margin:0 0 4px;color:var(--ink);text-transform:none;letter-spacing:0;font-size:20px}
.p-pick-in p{margin:0 0 12px;font-size:14px;color:var(--muted)}
.p-nums{display:grid;grid-template-columns:repeat(auto-fill,minmax(48px,1fr));gap:6px;margin-bottom:12px}
.p-nums button{font:inherit;font-weight:700;font-size:17px;min-height:46px;border:1.5px solid #c6c6d0;border-radius:9px;background:#fff;color:var(--ink);cursor:pointer}
.p-nums button.sel{background:var(--ink);border-color:var(--ink);color:#fff}
.p-pick-btns{display:flex;gap:8px;flex-wrap:wrap}
.p-msg{background:#fff;border-radius:14px;padding:22px;text-align:center;margin-top:20px}
/* caller side: Player cards section and the big QR */
.pl-row{display:flex;gap:12px;align-items:flex-start}
.pl-qr{flex:0 0 112px;width:112px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff;cursor:zoom-in}
.pl-qr svg{display:block;width:100%;height:auto}
.pl-btns{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.pl-btns .btn{padding:6px 10px;min-height:36px;font-size:14px}
.qrbig{position:fixed;inset:0;z-index:240;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2vh;padding:3vh 3vw;text-align:center}
.qrbig .qr{width:min(70vh,86vw);height:auto}
.qrbig h2{margin:0;font-family:Lora,Georgia,serif;font-size:clamp(24px,4vw,48px);color:var(--title);text-transform:none;letter-spacing:0}
.qrbig p{margin:0;font-size:clamp(15px,1.8vw,24px);color:var(--muted);font-weight:600}
.qrbig .closex{position:absolute;top:14px;right:14px}
@media (orientation:landscape) and (max-height:600px){.qrbig{flex-direction:row;gap:4vw}.qrbig .qr{width:min(84vh,50vw)}.qrbig .words{max-width:40vw}}

/* ===================== Premium UI: one design system for every screen =====================
   Tokens live in :root (ground, surface, line, ink, muted, chip). Buttons come in four kinds:
   primary (one per screen: Call Next), secondary (.btn), danger (.btn.warn / .btn.danger) and icon
   (.btn.round / .btn.iconbtn). Same font, weight, corners and focus ring everywhere. */
body{background:var(--bg);font-feature-settings:"cv11","ss01"}
.btn{min-height:40px;padding:0 16px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);font-size:14px;font-weight:600;gap:8px;box-shadow:none;transition:background .15s,border-color .15s,color .15s,transform .05s}
@media (hover:hover){.btn:hover{background:#F4F2EE;border-color:#D6D2CA}}
.btn:active{background:#ECE9E3;transform:translateY(1px)}
.btn.primary{min-height:52px;border-radius:12px;background:var(--inner-deep);border-color:var(--inner-deep);color:#fff;font-size:17px;font-weight:600;padding:0 18px;box-shadow:0 1px 0 rgba(0,0,0,.08)}
@media (hover:hover){.btn.primary:hover{background:color-mix(in srgb,var(--inner-deep) 86%,black);border-color:color-mix(in srgb,var(--inner-deep) 86%,black)}}
.btn.primary:active{background:color-mix(in srgb,var(--inner-deep) 80%,black);box-shadow:none;transform:translateY(1px)}
.btn.ghost{background:var(--surface);border-color:var(--line);color:var(--ink)}
.btn.round{width:40px;height:40px;min-height:40px;padding:0;border-radius:10px}
.btn.iconbtn{width:52px;height:52px;min-height:52px;border-radius:12px}
.btn.warn{color:#B00D27;border-color:#F0C3CB;background:var(--surface)}
@media (hover:hover){.btn.warn:hover{background:#FDF3F5;border-color:#E59AA8}}
.btn.danger,#reset.armed,#pClear.armed,#wipeBtn.armed{background:var(--outer-deep);border-color:var(--outer-deep);color:#fff}
.btn.sm{min-height:34px;padding:0 10px;font-size:13px}
.btn:disabled,.btn:disabled:hover{opacity:1;background:var(--bg);border-color:#EEECE7;color:#A9A5AE;cursor:default;transform:none;box-shadow:none}
.btn.primary:disabled{background:color-mix(in srgb,var(--inner) 35%,white);border-color:transparent;color:#fff}
.btn:focus-visible,.chip:focus-visible,select:focus-visible,input:focus-visible,.tile:focus-visible,.s-seg button:focus-visible{outline:none;box-shadow:0 0 0 3px #fff,0 0 0 5px #2E6DA4}
.btn.on{background:#FFF4D9;border-color:#C98A00;color:#6E4B00}
.btn .i{width:18px;height:18px}
.btn.iconbtn .i{width:22px;height:22px}
/* keyboard hints: only where there's a keyboard */
.kh{font-size:11px;font-weight:600;line-height:1;padding:3px 6px;border-radius:5px;border:1px solid #D6D2CA;color:var(--muted)}
.btn.primary .kh{border-color:rgba(255,255,255,.45);color:#fff}
.btn.warn .kh{border-color:#F0C3CB;color:#B00D27}
#reset.armed .kh{display:none}
@media (hover:none) and (pointer:coarse),(max-width:600px){.kh{display:none}}
/* pills */
.pill{display:inline-flex;align-items:center;gap:8px;height:36px;padding:0 14px;border-radius:999px;background:var(--chip);color:var(--ink);font-size:14px;font-weight:600;white-space:nowrap}
.pill.red{background:#FBE7EA;color:#A00D25}
.pill .i{width:16px;height:16px}
.pbar{display:block;position:relative;width:72px;height:6px;border-radius:3px;background:#E1DED7;overflow:hidden}
.pbar span{position:absolute;left:0;top:0;bottom:0;width:0;background:var(--inner);border-radius:3px;transition:width .3s}
/* top bar (replaces the big banner) */










/* layout + panels */



.panel{border-radius:16px;border-color:var(--line);padding:20px}

h2{font-size:15px;font-weight:700;color:var(--ink);text-transform:none;letter-spacing:0;margin:16px 0 8px}
.checker > h2{margin:6px 0 4px}
.checker > h2{display:flex;align-items:center;flex-wrap:wrap}
.checker > h2 .tog{flex:1 1 auto;min-width:0;min-height:40px;flex-direction:row-reverse;justify-content:space-between}

.tog{gap:8px}
.tog .tri{width:8px;height:8px;border:0;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(-135deg);margin:4px 6px 0}
.tog[aria-expanded=false] .tri{transform:rotate(45deg);margin-top:-2px}


.sublbl{font-size:13px;font-weight:600;color:var(--muted);text-transform:none;letter-spacing:0;margin:8px 0 10px}
.sublbl span{font-weight:500}
/* Now Calling card */






.lb{display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;width:40px;height:40px;border-radius:10px;color:#fff;font-family:Bitter,Georgia,serif;font-weight:900;font-size:24px;line-height:1}






.countdown{width:100%;display:flex;align-items:center;gap:10px;margin-top:2px}
.countdown .track{flex:1;margin:0;background:#EDEBE6}
.countdown .cdText{white-space:nowrap}
.countdown.paused .fill{background:#C98A00}
/* settings rows with switches */
.srow{display:flex;align-items:center;gap:12px;padding:12px 0;border-top:1px solid var(--line2);cursor:pointer}
.secbody > .srow:first-child{border-top:0}
.stext{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px;cursor:pointer}
.sname{font-size:15px;font-weight:600;color:var(--ink)}
.shint{font-size:13px;color:var(--muted);font-weight:400;line-height:1.35}
.shint a{color:inherit;font-weight:600;text-decoration:underline}
.switch:disabled{opacity:.45}
input.switch{-webkit-appearance:none;appearance:none;flex:0 0 auto;width:44px;height:26px;margin:0;border-radius:13px;background:#D9D6CF;position:relative;cursor:pointer;transition:background .2s}
input.switch::before{content:"";position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.2);transition:transform .2s}
input.switch:checked{background:var(--inner)}
input.switch:checked::before{transform:translateX(18px)}
input.switch:focus-visible{outline:none;box-shadow:0 0 0 3px #fff,0 0 0 5px #2E6DA4}
.chip{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--chip);color:var(--ink);font:inherit;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap}
.chip .i{width:16px;height:16px}
.chip .chev{font-size:11px;transition:transform .2s}
.chip[aria-expanded=true]{border-color:var(--inner);background:color-mix(in srgb,var(--inner) 10%,white);color:color-mix(in srgb,var(--inner) 75%,black)}
.chip[aria-expanded=true] .chev{transform:rotate(180deg)}
.spick{margin:0 0 12px;padding:12px;border-radius:12px;background:var(--bg);border:1px solid var(--line)}
.qsecs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin:8px 0}
.qsecs button{height:36px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--ink);font:inherit;font-size:14px;font-weight:600;cursor:pointer}
.qsecs button[aria-pressed=true]{background:var(--inner-deep);border-color:var(--inner-deep);color:#fff}
.spick .rng{display:flex;align-items:center;gap:10px}
.spick .rng input{flex:1;width:auto}
.spick .rng span{font-size:13px;font-weight:600;min-width:32px;text-align:right}
.voice{margin:0 0 12px;border-radius:12px;background:var(--bg);border-color:var(--line);padding:12px}
.voice select,.pick select{border:1px solid #D6D2CA;border-radius:10px;min-height:44px}
/* Win With: pattern tiles */
.wins{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.wins label.ptile{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;min-height:76px;padding:8px 4px;border-radius:12px;border:1px solid var(--line);background:var(--surface);font-size:13px;font-weight:600;text-align:center;cursor:pointer;line-height:1.15}
.wins label.ptile input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
/* a picked pattern is green in every theme (not the theme's colour), so "on" always reads the same */
.wins label.ptile:has(input:checked){border:2px solid #1E7B3A;background:#E7F4EA;padding:7px 3px}
.wins label.ptile:has(input:focus-visible){box-shadow:0 0 0 3px #fff,0 0 0 5px #2E6DA4}
.wins .pat{width:32px;height:32px}
.wins .pat rect{fill:#E8E5DF}.wins .pat rect.on{fill:#8E8A94}
.wins label.ptile:has(input:checked) .pat rect.on{fill:#1E7B3A}
@media (hover:hover){.wins label.ptile:hover{border-color:#D6D2CA}}
.gbtns{margin-top:16px}.gbtns .btn{flex:1}
.d-players .btn{width:100%}
/* Master board: letter chips, card-like tiles, called = letter tint + a large faint check behind */
.board{gap:10px}
.col{border:0;border-radius:0;overflow:visible;background:none;display:flex;flex-direction:column;gap:6px}
.col .h{height:40px;border-radius:10px;font-size:22px;line-height:40px}
.tile{min-height:56px;padding:0 10px;border:1px solid #EEECE7;border-top:1px solid #EEECE7;border-radius:10px;background:var(--surface);overflow:hidden}
.tile svg{position:relative;z-index:1;width:40px;height:40px}
.tile .n{position:relative;z-index:1;font-size:13px}
.tile.on{background:color-mix(in srgb,var(--c) 15%,white);border-color:transparent}
.tile.on::before{content:none!important}
.tile.on::after{content:""!important;position:absolute;right:4px!important;left:auto!important;top:50%!important;width:46px!important;height:46px!important;transform:translateY(-50%);background:var(--c)!important;opacity:.22;z-index:0;-webkit-mask:var(--ck) center/contain no-repeat;mask:var(--ck) center/contain no-repeat}
.tile.last{outline:none;border:2px solid var(--c)}
@media (hover:hover){.tile:hover{border-color:#D6D2CA}}

/* Called So Far chips, card grid, card maps */
.history span{background:var(--chip);font-size:13px}




.checker input[type=number]{border:1px solid #D6D2CA;border-radius:10px}
.mini{border:0;gap:3px;max-width:360px}
.mini div{position:relative;border:1px solid #EEECE7;border-radius:8px;background:var(--surface)}
.mini div svg,.mini div span{position:relative;z-index:1}
.mini .lh{border:0;border-radius:7px;padding:4px 0}
.mini .hit,.mini .win{background:color-mix(in srgb,var(--c) 15%,white);border-color:transparent}
.mini .hit::after,.mini .win::after{content:"";position:absolute;inset:10%;z-index:0;background:var(--c);opacity:.22;-webkit-mask:var(--ck) center/contain no-repeat;mask:var(--ck) center/contain no-repeat}
.mini .win{box-shadow:inset 0 0 0 3px var(--outer)}
.mini .free::after{content:none}
.verdict{padding:10px 12px;border-radius:12px;background:var(--bg);font-weight:600}
.verdict.won{background:#FBE7EA;font-weight:700}
/* snackbar / banners / help keep the system look */
.help .card{border-radius:20px;padding:24px;max-width:460px}
.help h3{font-size:22px;font-weight:700;margin:0 0 12px}
.help td{padding:9px 0;border-top:1px solid var(--line2)}
.help kbd{background:var(--bg);border-color:#D6D2CA}
.help .closex{top:16px;right:16px}
.help .row .btn{flex:1}
/* Game Setup panel */
.info{background:var(--bg);border-bottom:1px solid var(--line);padding:20px 64px 20px 24px}
.info .closex{top:16px;right:16px}
.info h2{margin:18px 0 8px}
.field .lbl{text-transform:none;letter-spacing:0;font-size:13px;font-weight:600}
.print a.btn{min-height:56px;border-radius:12px}
.print a.btn .i{width:22px;height:22px;color:var(--inner)}
.pl-qr{border-radius:12px}
/* phone */
@media (max-width:600px){
  
  
  
  
  
  
  
  
  
  
  
  .panel{padding:16px}
  
  
  
  
  .col .h{height:32px;line-height:32px;font-size:18px}
  .tile{min-height:0;padding:6px 2px 5px;border-radius:9px}
  .tile.on::after{right:50%!important;top:4px!important;width:30px!important;height:30px!important;transform:translateX(50%)}
}
@media (max-width:900px){.tile.on::after{width:36px!important;height:36px!important}}


/* ===================== Premium UI: presenter ===================== */
.stage{background:var(--bg);--sface:#FFFFFF;--sline:var(--line);--sink:var(--ink);--smuted:var(--muted);--schip:var(--chip)}
.stage .s-top{border-bottom:3px solid var(--outer);background:color-mix(in srgb,var(--inner) 9%,white)}
.stage .s-top .scene.sl{position:absolute;inset:auto;top:0;bottom:0;height:100%;width:auto;aspect-ratio:500/188}
.stage .s-top .scene.sl{left:0}
.stage .s-top::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.7) 28%,rgba(255,255,255,.7));pointer-events:none}
.stage .s-top .words,.stage .s-top .s-tools{z-index:1}
.stage .s-top .words{text-shadow:0 0 8px #fff,0 0 16px #fff,0 0 24px #fff;gap:6px}
.stage .s-tools span{font-family:inherit;font-size:inherit;font-weight:inherit;color:inherit}
.stage .s-hcount span{font-family:Inter,system-ui,sans-serif;font-weight:600;font-size:inherit;color:inherit}
.stage .s-hcount{display:flex!important;gap:8px;justify-content:center;flex-wrap:wrap;text-shadow:none}
.stage .s-hcount .pill{background:rgba(255,255,255,.88);box-shadow:0 1px 2px rgba(0,0,0,.08);height:32px;font-size:14px}
.stage .s-hcount .pill.red{background:#FBE7EA}
.stage .s-hcount .pbar{width:56px}

.stage .s-tools .btn{background:rgba(255,255,255,.9);border-color:rgba(0,0,0,.1);backdrop-filter:blur(4px)}
.stage .s-tools #sCtl[aria-expanded=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.stage .s-main{padding:2vh 3vw}
/* the call: picture in a tinted halo, letter badge, big name */
.stage .s-halo{display:flex;align-items:center;justify-content:center;border-radius:50%;width:min(52vh,42vw);height:min(52vh,42vw);background:radial-gradient(circle,color-mix(in srgb,var(--c) 16%,transparent) 0 62%,transparent 63%);flex:0 0 auto}
.stage .s-halo svg{width:78%!important;height:78%!important}
.stage .s-call{display:flex;align-items:center;justify-content:center;gap:.3em;color:var(--sink)}
.stage .s-call b.lb{width:1.15em;height:1.15em;border-radius:.22em;font-size:.92em;margin:0;color:#fff;font-family:Bitter,Georgia,serif;font-weight:900}
.stage .s-fact{color:var(--smuted)}
/* start screen */
.s-start{display:flex;align-items:center;justify-content:center;gap:4vw;flex-wrap:wrap;text-align:left}
.s-qr{background:#fff;border-radius:20px;padding:14px;box-shadow:0 2px 12px rgba(0,0,0,.08);line-height:0}
.s-qr svg{width:min(34vh,30vw)!important;height:min(34vh,30vw)!important}
.s-startw{display:flex;flex-direction:column;gap:1.4vh;max-width:min(620px,48vw)}
.stage .s-start .s-wait{color:var(--sink);font-weight:700;font-size:clamp(26px,3.4vw,56px);line-height:1.1}
.s-startl{font-size:clamp(16px,1.7vw,28px);color:var(--smuted);font-weight:600}
.s-startp{font-size:clamp(15px,1.4vw,24px);color:var(--smuted)}
.s-startp b{color:var(--sink)}
/* start screen, option B: theme row, then "How are you playing?" over phones (QR) and paper (PDFs) */
.s-start{flex-direction:column;flex-wrap:nowrap;gap:1.8vh;text-align:center;width:100%;max-width:900px;margin:0 auto}
.s-setup{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;box-sizing:border-box;background:var(--sface);border:1px solid var(--sline);border-radius:16px;padding:8px 12px}
.s-setup .btn{flex:none}.s-setup .gth{width:clamp(30px,2.4vw,38px);height:clamp(30px,2.4vw,38px)}
.s-setup .sname{display:flex;flex-direction:column;flex:1 1 auto;min-width:0;text-align:left;color:var(--sink)}
.s-setup .sname b{font-size:clamp(15px,1.3vw,20px);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.s-setup .sname small{font-size:clamp(12px,.95vw,15px);color:var(--smuted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.s-setup .btn,.s-way .btn{background:var(--sface);border-color:var(--sline);color:var(--sink);white-space:nowrap;min-height:40px}
.stage .s-now .s-setup svg,.stage .s-now .s-way .btn svg{width:20px;height:20px;flex:none}
.s-how{font-weight:800;color:var(--sink);font-size:clamp(18px,1.8vw,28px)}
.s-ways{display:flex;justify-content:center;gap:16px;width:100%}
.s-way{flex:1 1 0;min-width:0;max-width:440px;background:var(--sface);border:1px solid var(--sline);border-radius:18px;padding:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;box-sizing:border-box}
.s-wt{display:flex;align-items:center;gap:8px;font-weight:800;color:var(--sink);font-size:clamp(16px,1.6vw,26px)}
.stage .s-now .s-wt svg{width:1.1em;height:1.1em;flex:none;color:var(--inner)}
.s-way .btn{width:100%;justify-content:center}
.s-wn{color:var(--smuted);font-size:clamp(13px,1.05vw,17px)}
.s-way .btn i{font-style:normal}
button.s-qr{position:relative;border:1px solid var(--sline);box-shadow:none;padding:8px;cursor:zoom-in;font:inherit}
.stage .s-now .s-way .s-qr svg{width:min(24vh,18vw)!important;height:min(24vh,18vw)!important}
.s-zoom{position:absolute;right:-10px;bottom:-10px;width:32px;height:32px;border-radius:50%;background:var(--sface);border:1px solid var(--sline);display:grid;place-items:center;color:var(--sink)}
.stage .s-now .s-way .s-qr .s-zoom svg{width:16px!important;height:16px!important}
.s-pbig{line-height:0;color:var(--sink)}.stage .s-now .s-pbig svg{width:min(11vh,8vw);height:min(11vh,8vw)}
/* side panel: a card with tabs and a separate eye */
.stage .s-side{background:var(--sface);border:1px solid var(--sline);border-radius:20px;padding:16px;margin:0}

.s-tabs{display:flex;align-items:center;gap:8px;max-width:100%}
.s-seg{border:0;background:var(--schip);border-radius:10px;padding:3px;gap:2px;min-width:0;flex:0 1 auto}
.s-seg button,.s-seg button + button{border:0;border-radius:8px;background:transparent;color:var(--smuted);min-height:34px;padding:6px 14px}
.s-seg button[aria-pressed=true]{background:var(--sface);color:var(--sink);box-shadow:0 1px 3px rgba(0,0,0,.12)}
.s-tabs .eye{flex:0 0 auto;width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--sline);border-radius:10px;background:var(--sface);color:var(--sink);cursor:pointer;padding:0}
.s-tabs .eye .i{width:18px;height:18px}
.s-tabs .eye[aria-pressed=false]{background:var(--schip);color:var(--smuted)}
.s-tabs .eye:focus-visible{outline:none;box-shadow:0 0 0 3px #fff,0 0 0 5px #2E6DA4}
.stage:not(.status-on) .s-side{background:transparent;border-color:transparent}
.s-cg div{border:1px solid var(--sline);background:var(--sface);color:var(--sink);border-radius:8px}
.s-wl li{background:var(--schip);color:var(--sink)}
/* Called board: faint check watermark, uncalled faded */
.s-mb .t{background:var(--sface);border-color:var(--sline)}
.s-mb .t svg{position:relative;z-index:1}
.s-mb .t.on{background:color-mix(in srgb,var(--c) 15%,var(--sface));border-color:transparent}
.s-mb .t.on::before{content:none}
.s-mb .t.on::after{content:"";position:absolute;inset:8%;right:8%;bottom:8%;width:auto;height:auto;z-index:0;background:var(--c);opacity:.22;-webkit-mask:var(--ck) center/contain no-repeat;mask:var(--ck) center/contain no-repeat}
.s-mb .t:not(.on) svg{opacity:.35;filter:grayscale(.6)}
/* bottom controls */
.stage .s-bar{background:transparent;border-top:0}
.stage .s-bar .btn.primary{min-height:60px;border-radius:14px;font-size:20px;min-width:260px}
.stage .s-bar .btn.iconbtn{width:60px;height:60px}
/* Hold Undo for New Game: no text selection or long-press menu, and a bar fills over 3 seconds */
#sUndo{position:relative;overflow:hidden;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.stage .s-bar{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}   /* no text highlight around the call buttons */
#sUndo::after{content:'';position:absolute;inset:0;background:color-mix(in srgb,var(--outer) 30%,transparent);transform:scaleX(0);transform-origin:left;pointer-events:none}   /* fills the whole button, so it shows around a thumb */
#sUndo.holding::after{animation:holdfill 3s linear forwards}
/* Hold Call Next for Auto-Call: a small second line says so. Both versions share one grid cell and
   are shorter than "Call Next", so the button is no wider than before and never changes size. */
#sNext{position:relative;overflow:hidden;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
#sNext .nx{display:flex;flex-direction:column;align-items:center;line-height:1.1;min-width:0}
#sNext .nsub{display:grid;font-size:12px;font-weight:500;letter-spacing:.01em;opacity:.85;margin-top:3px;white-space:nowrap}
#sNext .nsub>span{grid-area:1/1;text-align:center}
#sNext .nsub .on,#sNext.autoon .nsub .off{visibility:hidden}
#sNext.autoon .nsub .on{visibility:visible}
#sNext::after{content:'';position:absolute;inset:0;background:rgba(255,255,255,.28);transform:scaleX(0);transform-origin:left;pointer-events:none}
#sNext.holding::after{animation:holdfill 3s linear forwards}
@keyframes holdfill{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.stage .s-bar .countdown .track{background:color-mix(in srgb,var(--sink) 12%,transparent)}
.stage .s-bar .cdText{color:var(--smuted)}
/* controls drawer */
.s-drawer{background:var(--surface);border-color:var(--line);border-radius:20px;box-shadow:0 24px 60px rgba(0,0,0,.25);padding:18px 56px 20px 22px}
.s-drawer h3{font-size:15px;color:var(--ink);text-transform:none;letter-spacing:0;font-weight:700;margin:0 0 4px}
.s-drawer label.srow{display:flex;align-items:center;gap:12px}
.s-drawer .stext{align-items:flex-start;text-align:left;display:flex;flex-direction:column;gap:2px}
.s-drawer .shint{font-size:13px}
.s-drawer .sname{font-size:15px}
/* card pop-up + the bingo moment */
.s-card .s-card-in{border-radius:20px}
.s-bigb,#sCardBack{display:none}
.s-card.bingo .s-bigb{display:block;font-family:Bitter,Georgia,serif;font-weight:900;font-size:clamp(48px,8vw,120px);line-height:1;color:var(--outer);text-align:center;letter-spacing:.02em;animation:bpop .5s cubic-bezier(.2,1.6,.4,1)}
.s-card.bingo #sCardT{text-align:center;font-size:clamp(18px,2vw,28px)}
.s-card.bingo #sCardBack{display:flex;width:100%;margin-top:12px}
.s-card.bingo .verdict{display:none}
@keyframes bpop{from{transform:scale(.4);opacity:0}to{transform:scale(1);opacity:1}}
.confetti{position:absolute;inset:0;pointer-events:none;overflow:hidden;display:none}
.s-card.bingo .confetti{display:block}
.confetti i{position:absolute;top:-20px;width:10px;height:16px;border-radius:2px;opacity:.9;animation:cfall 2.8s linear forwards}
.confetti i:nth-child(5n+1){background:#C8102E}.confetti i:nth-child(5n+2){background:#1F7A3A}.confetti i:nth-child(5n+3){background:#E0A100}.confetti i:nth-child(5n+4){background:#2E6DA4}.confetti i:nth-child(5n){background:#7A2368}
.confetti i:nth-child(1){left:0%;animation-delay:0.00s;transform:rotate(0deg)}.confetti i:nth-child(2){left:37%;animation-delay:0.13s;transform:rotate(53deg)}.confetti i:nth-child(3){left:74%;animation-delay:0.26s;transform:rotate(106deg)}.confetti i:nth-child(4){left:11%;animation-delay:0.39s;transform:rotate(159deg)}.confetti i:nth-child(5){left:48%;animation-delay:0.52s;transform:rotate(32deg)}.confetti i:nth-child(6){left:85%;animation-delay:0.65s;transform:rotate(85deg)}.confetti i:nth-child(7){left:22%;animation-delay:0.78s;transform:rotate(138deg)}.confetti i:nth-child(8){left:59%;animation-delay:0.91s;transform:rotate(11deg)}.confetti i:nth-child(9){left:96%;animation-delay:1.04s;transform:rotate(64deg)}.confetti i:nth-child(10){left:33%;animation-delay:1.17s;transform:rotate(117deg)}.confetti i:nth-child(11){left:70%;animation-delay:1.30s;transform:rotate(170deg)}.confetti i:nth-child(12){left:7%;animation-delay:0.03s;transform:rotate(43deg)}.confetti i:nth-child(13){left:44%;animation-delay:0.16s;transform:rotate(96deg)}.confetti i:nth-child(14){left:81%;animation-delay:0.29s;transform:rotate(149deg)}.confetti i:nth-child(15){left:18%;animation-delay:0.42s;transform:rotate(22deg)}.confetti i:nth-child(16){left:55%;animation-delay:0.55s;transform:rotate(75deg)}.confetti i:nth-child(17){left:92%;animation-delay:0.68s;transform:rotate(128deg)}.confetti i:nth-child(18){left:29%;animation-delay:0.81s;transform:rotate(1deg)}.confetti i:nth-child(19){left:66%;animation-delay:0.94s;transform:rotate(54deg)}.confetti i:nth-child(20){left:3%;animation-delay:1.07s;transform:rotate(107deg)}.confetti i:nth-child(21){left:40%;animation-delay:1.20s;transform:rotate(160deg)}.confetti i:nth-child(22){left:77%;animation-delay:1.33s;transform:rotate(33deg)}.confetti i:nth-child(23){left:14%;animation-delay:0.06s;transform:rotate(86deg)}.confetti i:nth-child(24){left:51%;animation-delay:0.19s;transform:rotate(139deg)}.confetti i:nth-child(25){left:88%;animation-delay:0.32s;transform:rotate(12deg)}.confetti i:nth-child(26){left:25%;animation-delay:0.45s;transform:rotate(65deg)}.confetti i:nth-child(27){left:62%;animation-delay:0.58s;transform:rotate(118deg)}.confetti i:nth-child(28){left:99%;animation-delay:0.71s;transform:rotate(171deg)}
@keyframes cfall{to{top:110%;transform:rotate(540deg)}}
@media (prefers-reduced-motion:reduce){.confetti,.s-card.bingo .s-bigb{animation:none}.confetti{display:none!important}}
/* dark presenter: the scene stays, under a dim wash */
.stage.dark{--sface:#1B1C21;--sline:#2C2D34;--sink:#F2F1EE;--smuted:#A7A4AD;--schip:#24252B;background:#111216;color:var(--sink)}
.stage.dark .s-top{background:#16171C}
.stage.dark .s-top::after{background:rgba(14,15,20,.62)}
.stage.dark .s-top .words{text-shadow:0 0 10px rgba(0,0,0,.8)}
.stage.dark .s-top h1{color:color-mix(in srgb,var(--title) 55%,white)}
.stage.dark .s-top .ttl span{color:color-mix(in srgb,var(--subtitle) 50%,white)}
.stage.dark .s-hcount .pill{background:rgba(27,28,33,.9);color:#F2F1EE}
.stage.dark .s-hcount .pill.red{background:#4A1620;color:#FFD6DD}
.stage.dark .s-hcount .pbar{background:#3A3B42}
.stage.dark .s-tools .btn{background:rgba(27,28,33,.9);border-color:#3A3B42;color:#F2F1EE}
.stage.dark .s-bar .btn:not(.primary){background:#1B1C21;border-color:#3A3B42;color:#F2F1EE}
.stage.dark .s-bar .btn:disabled{background:#17181C;color:#5A5960;border-color:#26272D}
.stage.dark .s-bar .btn.on{background:#3A2E10;border-color:#C98A00;color:#FFD98A}
.stage.dark .s-wait,.stage.dark .s-call{color:var(--sink)}
.stage.dark .s-halo{background:radial-gradient(circle,color-mix(in srgb,var(--c) 26%,transparent) 0 62%,transparent 63%)}
.stage.dark .s-qr{box-shadow:none}
.stage.dark .s-mb .t.on{background:color-mix(in srgb,var(--c) 30%,#1B1C21)}
.stage.dark .s-mb .t.on::after{opacity:.35}
.stage.dark .s-mb .t:not(.on) svg{opacity:.5}
.stage.dark .s-cg div.win{background:var(--outer-deep);border-color:var(--outer-deep);color:#fff}
.stage.dark .s-wl .callno{color:var(--smuted)}
/* phones and short screens */
@media (orientation:portrait){
  .stage .s-halo{width:min(30vh,66vw);height:min(30vh,66vw)}
  .stage .s-halo svg{width:84%!important;height:84%!important}
  .stage.view-board .s-halo{width:min(22vh,52vw);height:min(22vh,52vw)}
  .stage .s-side{padding:12px;border-top:1px solid var(--sline)}
  .s-start{gap:1.2vh;flex-direction:column;text-align:center}
  .s-startw{max-width:none;align-items:center}
  .s-qr svg{width:min(26vh,56vw)!important;height:min(26vh,56vw)!important}
  .s-setup{padding:6px 8px;gap:6px}
  .s-setup .btn{min-height:36px;padding:0 10px;font-size:14px}
  .s-how{font-size:16px}.s-ways{gap:10px}.s-way{padding:8px;gap:6px;border-radius:14px}.s-wt{font-size:15px}
  .stage .s-now .s-way .s-qr svg{width:min(28vw,18vh)!important;height:min(28vw,18vh)!important}
  .stage .s-now .s-pbig svg{width:min(12vw,8vh);height:min(12vw,8vh)}
  .s-way .btn{font-size:13px;padding:6px;min-height:36px;white-space:normal;line-height:1.15}.s-wn{font-size:12px}.s-way .btn i{display:none}
  .stage .s-bar .btn.primary{min-width:0;min-height:54px;font-size:18px}
  .stage .s-bar .btn.iconbtn{width:54px;height:54px}
}
@media (orientation:portrait) and (max-width:520px){
  .stage .s-hcount{justify-content:flex-start}
  .stage .s-hcount .pill{height:26px;font-size:12px;padding:0 10px}
  .stage .s-hcount .pbar{width:36px}
}
@media (orientation:landscape) and (max-height:520px){
  .stage .s-halo{width:min(46vh,30vw);height:min(46vh,30vw)}
  .stage .s-hcount .pill{height:24px;font-size:12px;padding:0 9px}
  .stage .s-hcount .pbar{display:none}
  .stage .s-top .words{flex-direction:row;align-items:center;justify-content:flex-start;gap:10px;padding:0 270px 0 3vw}
  .stage .s-top .ttl{flex-wrap:nowrap;gap:8px;white-space:nowrap}
  .stage .s-hcount{flex-wrap:nowrap}
  .s-start{flex-wrap:nowrap;gap:4px;flex-direction:column}
  .s-setup{padding:3px 6px;gap:6px;border-radius:12px}
  .s-setup .btn{min-height:30px;padding:0 10px;font-size:13px}
  .s-how,.s-pbig{display:none}.s-ways{gap:8px}.s-way{padding:6px 4px;gap:4px;border-radius:12px}
  button.s-qr{padding:6px}.s-wt{font-size:14px}
  .s-start.has-restore .s-startp{display:none}   /* Restore needs the room; Win With is in Controls */
  .stage .s-now .s-way .s-qr svg{width:min(30vh,18vw)!important;height:min(30vh,18vw)!important}
  .s-way .btn{font-size:12px;padding:4px 6px;min-height:30px;gap:5px}.s-way .btn i,.s-wn{display:none}
  .stage .s-now .s-way .btn svg{width:16px;height:16px}
  .s-startw{flex:1 1 0;min-width:0;max-width:none;align-items:flex-start}
  .stage .s-side{padding:8px;border-radius:14px}
  .s-qr{padding:8px;border-radius:12px}
  .s-qr svg{width:min(44vh,24vw)!important;height:min(44vh,24vw)!important}
  .stage .s-start .s-wait{font-size:22px}
  .s-startl,.s-startp{font-size:14px}
  .stage .s-bar .btn.primary{min-height:44px;font-size:17px;min-width:170px}
  #sNext{padding-top:3px;padding-bottom:3px}#sNext .nsub{font-size:11px;margin-top:1px}   /* the second line fits in 44px */
  .stage .s-bar .btn.iconbtn{width:44px;height:44px;min-height:44px}
  .s-tabs .eye{width:32px;height:32px}
  .s-seg button,.s-seg button + button{min-height:28px;padding:4px 8px}
}
@media (orientation:landscape){.stage .s-side{margin:2vh 3vw 2vh 0;padding:16px}}
@media (orientation:landscape) and (max-height:340px){   /* tiny sideways phones: Win With gives way, and with Restore showing a smaller QR makes room */
  .s-start .s-startp{display:none}
  .s-start.has-restore{gap:2px}.s-start.has-restore .s-way{padding:3px 4px;gap:2px}
  .stage .s-now .s-start.has-restore .s-way .s-qr > svg{width:22vh!important;height:22vh!important}
}
@media (orientation:landscape) and (max-height:520px){.stage .s-side{margin:1vh 3vw 1vh 0;padding:8px}}

/* ===================== Premium UI: player card ===================== */
body.player{background:var(--bg)}
.p-top .btn{min-height:44px}
.p-top .p-win{font-size:13px}
.pc-cell.on{background:color-mix(in srgb,var(--c) 15%,white)}
.pc-cell.on::before{content:none}
.pc-cell.on::after{right:auto;top:auto;inset:10%;width:auto;height:auto;background:var(--c);opacity:.22;z-index:0}
.pc-cell svg,.pc-cell .pc-nm{position:relative;z-index:1}
.p-nums button{border:1px solid var(--line);border-radius:10px}
.p-nums button.sel{background:var(--ink);border-color:var(--ink)}
.p-pick-in{border-radius:20px;padding:22px}
.p-bingo{border-radius:14px}

/* ===================== Premium UI: Game Setup ===================== */
.info .panel{border-radius:16px}
.info .pl-btns .btn{min-height:40px}
.info .print .btns a.btn{justify-content:flex-start;text-align:left}
@media (max-width:600px){
  .info{padding:60px 12px 16px}
  .info .closex{top:12px;right:12px}
  .info .panel{padding:16px}
  .pl-row{gap:12px}
}

/* review fixes: pop-ups stay light cards in Dark Presenter, so give them dark text */
.stage.dark .help .card,.stage.dark .s-card-in,.stage.dark .s-drawer,.stage.dark .qrbig{color:var(--ink)}
/* key hints in Controls: after each setting's name, and on its buttons (hidden on touch screens, see .kh) */
.srow .sname .kh{margin-left:8px;vertical-align:2px}
.stage.dark .kh{border-color:var(--sline);color:var(--smuted)}
.stage.dark .btn.primary .kh{border-color:rgba(255,255,255,.45);color:#fff}   /* on the green button: as in light */
.s-drawer .gbtns .btn{white-space:nowrap}
@media (max-height:520px){.s-card.bingo .s-bigb{font-size:40px}.s-card.bingo #sCardT{font-size:16px;margin:4px 0}}

/* ===================== Phone polish ===================== */
/* titles never wrap: they shrink to fit instead */
.stage .s-top .ttl{flex-wrap:nowrap;white-space:nowrap;min-width:0;max-width:100%}
.stage .s-top h1,.stage .s-top .ttl span{white-space:nowrap}


@media (orientation:portrait) and (max-width:520px){
  .stage .s-top h1{font-size:min(24px,5.6vw)}.stage .s-top .ttl span{font-size:min(16px,3.8vw)}
  .stage .s-hcount{flex-wrap:nowrap}.stage .s-hcount .pill{font-size:min(12px,3.1vw);padding:0 8px}
  .stage .s-top .ttl{gap:6px}
}

/* scenes add nothing on a phone's cramped header: drop them */
@media (max-width:600px),(max-height:520px){
  .stage .s-top .scene{display:none}
  .stage .s-top::after{content:none}
  
}
/* phone portrait presenter: "Last Called" as picture chips only, so the tabs keep their room */

/* the close button (and, on a phone on its side, a Game Setup gear under it) */
.s-drawer .dtools{position:absolute;top:8px;right:8px;display:flex;flex-direction:column;gap:8px;z-index:2}
.s-drawer .dtools .dx{position:static}
/* phone on its side: Controls fill the width under the header, Call Settings and Game Settings side by side */
@media (orientation:landscape) and (max-height:520px){
  .stage .s-drawer{left:0;right:0;top:var(--stop,60px);bottom:0;width:auto;max-height:none;border-radius:0}
  .stage .s-drawer .dbody{grid-template-columns:minmax(0,1fr) minmax(0,1fr);padding-left:14px;gap:4px 18px}
}

/* ===================== Layout fixes ===================== */
/* Master Board's chevron on the right, like every other section */
.panel > h2:has(> .tog[data-sec=board]){display:flex;align-items:center;flex-wrap:wrap}
.tog[data-sec=board]{flex:1 1 auto;min-width:0;min-height:40px;flex-direction:row-reverse;justify-content:space-between}
/* fun fact: a fixed box two lines tall (--ffs = its font size), text centered and shrunk to fit */
.stage .s-fact{--ffs:clamp(15px,1.7vw,28px);font-size:var(--ffs);height:calc(var(--ffs) * 2.6);flex:0 0 auto;display:flex;align-items:center;justify-content:center;overflow:hidden;
  -webkit-line-clamp:unset;line-height:1.3;margin:1.2vh auto 0;width:min(900px,92%);max-width:none}
.stage .s-fact span{display:block;line-height:1.3}
@media (orientation:landscape) and (max-height:520px){.stage .s-fact{--ffs:13px;margin-top:2px}}
@media (orientation:portrait){.stage.status-on .s-fact{--ffs:13px;margin-top:4px;display:flex}}
/* Dark Presenter: card map / bingo card and the small pop-ups go dark too */
.stage.dark .s-card-in,.stage.dark .help .card{background:#1B1C21;color:var(--sink);box-shadow:0 18px 50px rgba(0,0,0,.6);border:1px solid #2C2D34}
.stage.dark .s-card-in h3,.stage.dark .help h3,.stage.dark #sCardT{color:var(--sink)}
.stage.dark .s-card .mini div{background:#24252B;border-color:#2C2D34;color:var(--sink)}
.stage.dark .s-card .mini .lh{color:#fff}
.stage.dark .s-card .mini .hit,.stage.dark .s-card .mini .win{background:color-mix(in srgb,var(--c) 30%,#1B1C21);border-color:transparent}
.stage.dark .s-card .mini .hit::after,.stage.dark .s-card .mini .win::after{opacity:.35}
.stage.dark .s-card .mini .free{color:color-mix(in srgb,var(--inner) 55%,white)}
.stage.dark .s-card .verdict{background:#24252B;color:var(--sink)}
.stage.dark .s-card .verdict.won{background:#4A1620}
.stage.dark .help td{border-top-color:#2C2D34}
.stage.dark .help kbd{background:#24252B;border-color:#3A3B42;color:var(--sink)}
.stage.dark .s-card-in .btn:not(.primary),.stage.dark .help .btn:not(.primary):not(.danger){background:#24252B;border-color:#3A3B42;color:var(--sink)}
.stage.dark .help .btn.warn{color:#FF9BAC;border-color:#6A2A36}
.stage.dark .s-wl .card{color:var(--outer);filter:brightness(1.9) saturate(1.1)}   /* dark letter colours on dark chips */

/* ===================== Recent calls beside the picture (portrait) ===================== */
.s-recent{display:none}
@media (orientation:portrait){
  .stage .s-recent{display:flex;flex-direction:column;justify-content:center;gap:6px;grid-row:1;grid-column:1;justify-self:end;align-self:start;z-index:1;
    height:min(30vh,66vw);min-height:0;
    --pv:min(48px,11vw,5.4vh)}
  .stage .s-recent:empty,.stage.view-board .s-recent{display:none}
  .stage .s-now{grid-row:1;grid-column:1}.stage .s-side{grid-row:2;grid-column:1}
  .s-pv{position:relative;width:var(--pv);height:var(--pv);border-radius:10px;background:color-mix(in srgb,var(--c) 18%,var(--sface));
    border:1.5px solid color-mix(in srgb,var(--c) 45%,transparent);display:flex;align-items:center;justify-content:center}
  .s-pv svg{width:74%;height:74%}
  .s-pv b{position:absolute;left:-5px;top:-5px;min-width:16px;height:16px;padding:0 3px;border-radius:5px;background:var(--c);color:#fff;
    font:900 11px/16px Bitter,Georgia,serif;text-align:center;box-shadow:0 0 0 1.5px var(--sface)}
  .stage.dark .s-pv{background:color-mix(in srgb,var(--c) 30%,var(--sface))}
}
/* tablet portrait: title left-aligned so it never runs under the header buttons */
@media (orientation:portrait) and (min-width:521px){.stage .s-top .words{padding:0 290px 0 3vw;align-items:flex-start}.stage .s-top .ttl{justify-content:flex-start}.stage .s-hcount{justify-content:flex-start}}
@media (orientation:portrait) and (min-width:601px){.stage .s-recent{--pv:min(72px,8vw,6vh);gap:10px}.s-pv b{font-size:14px;height:20px;line-height:20px;min-width:20px}}

/* Landscape: recent calls in a column between the big picture and the side panel */
@media (orientation:landscape){
  .stage .s-recent{display:flex;flex-direction:column;justify-content:center;gap:8px;grid-column:1;grid-row:2;justify-self:end;align-self:start;
    z-index:1;margin-right:1vw;--pv:min(72px,calc((min(52vh,42vw) - 32px) / 5))}
  .stage .s-recent:empty,.stage.view-board .s-recent{display:none}
  .s-pv{position:relative;width:var(--pv);height:var(--pv);border-radius:12px;background:color-mix(in srgb,var(--c) 18%,var(--sface));
    border:1.5px solid color-mix(in srgb,var(--c) 45%,transparent);display:flex;align-items:center;justify-content:center}
  .s-pv svg{width:74%;height:74%}
  .s-pv b{position:absolute;left:-6px;top:-6px;min-width:20px;height:20px;padding:0 4px;border-radius:6px;background:var(--c);color:#fff;
    font:900 14px/20px Bitter,Georgia,serif;text-align:center;box-shadow:0 0 0 1.5px var(--sface)}
  .stage.dark .s-pv{background:color-mix(in srgb,var(--c) 30%,var(--sface))}
}
@media (orientation:landscape) and (max-height:520px){
  .stage .s-recent{gap:4px;--pv:calc((min(46vh,30vw) - 16px) / 5)}
  .s-pv{border-radius:8px}
  .s-pv b{left:-4px;top:-4px;min-width:14px;height:14px;font-size:10px;line-height:14px;padding:0 2px;border-radius:4px}
}

/* ===================== One screen for every device ===================== */
/* the caller is one screen (#stage) for every device; there is no separate normal view */

.stage .s-top .s-tools{gap:8px}
@media (max-width:1100px),(max-height:520px){.stage .s-tools .lbl{display:none}.stage .s-tools .btn{width:44px;padding:0;justify-content:center}}
/* wider tabs panel so the tab names always fit */
@media (orientation:landscape){.stage{--sidew:minmax(360px,42vw)}}
@media (orientation:landscape) and (max-height:520px){.stage{--sidew:minmax(300px,50vw)}}
@media (orientation:landscape){.stage .s-halo{width:min(50vh,34vw);height:min(50vh,34vw)}}
.s-seg{flex:1 1 auto;display:flex}
.s-seg button,.s-seg button + button{flex:1 1 0;padding:6px 10px;text-overflow:clip}
@media (max-width:420px),(max-height:520px){.s-seg button,.s-seg button + button{padding:4px 6px;font-size:13px}}
/* Controls: Call Settings and Game Settings fold up with the arrow on the right */
.s-drawer h3{margin:0}
.s-drawer h3 .tog{width:100%;min-height:44px;flex-direction:row-reverse;justify-content:space-between;font-size:16px;font-weight:700;color:var(--ink)}
.s-drawer .dcol{border-bottom:1px solid var(--line2);padding-bottom:6px}
/* Game Setup: a full-width button at the bottom of Controls, pinned to the bottom edge when
   Controls scrolls (phones), so it's always in sight. It opens the full Game Setup page. */
/* Controls: the frame stays put and holds the close button and the Game Setup gear (top right, on every
   screen); the settings scroll inside .dbody. Padding lives on .dbody, so the frame has none. */
.s-drawer{display:flex;flex-direction:column;overflow:hidden;padding:0!important;
  min-height:104px}   /* never shorter than the close button + Game Setup gear (8 + 40 + 8 + 40 + 8), even with both sections folded */
.s-drawer .dbody{flex:1 1 auto;min-height:0;overflow:auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));
  gap:12px 26px;padding:18px 60px 18px 22px;align-items:start}
@media (orientation:landscape) and (max-height:520px){.stage .s-drawer .dbody{padding-top:8px;padding-bottom:8px}}
/* Game Setup opens over the screen, below the top bar */
.stage #info{position:absolute;left:0;right:0;top:var(--stop,80px);bottom:0;z-index:7;overflow:auto;border-bottom:0;margin:0}
/* Game Setup: one type scale for all three panels (the Game Setup column set the standard)
   panel title 17px · section header (h2, a fold's title) 15px · subheader (h3) 13px · body 13px muted */
#info .panel > h2:first-child{font-size:17px;margin:0 0 12px}
#info h2{font-size:15px;font-weight:700;color:var(--ink);margin:20px 0 8px;line-height:1.3}
#info h3{font-size:13px;font-weight:700;color:var(--ink);margin:14px 0 4px}
#info .note,#info .note li,#info .src{font-size:13px;line-height:1.5;color:var(--muted);margin:0 0 8px}
#info .note b,#info .note i{color:var(--ink)}
#info .note b{font-weight:600}
#info .ferr{font-size:13px;line-height:1.5;font-weight:600;color:#B00D27;margin:8px 0 0}
.stage.dark #info .ferr{color:#FF9BAC}
#info ol.note,#info ul.note{padding-left:20px}
#info .note li{margin:0 0 4px}
#info a:not(.btn){color:var(--inner-deep);font-weight:600}
#info .print .folder{margin:12px 0 6px}
#info code{font-size:12px;background:var(--chip);padding:1px 5px;border-radius:5px;overflow-wrap:anywhere}
#info code.cmd{display:block;margin:6px 0 2px;padding:8px 10px;border-radius:8px;white-space:normal;overflow-wrap:normal;color:var(--ink);line-height:1.6}
#info code.cmd span{white-space:nowrap}   /* wraps only between words, never inside --card-seed */
/* folds: a section header with the fold arrow on the right, like Controls */
#info details{border-top:1px solid var(--line2);padding:4px 0}
#info details:last-child{border-bottom:1px solid var(--line2)}
#info details[open]{padding-bottom:12px}
#info summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:48px}
#info summary::-webkit-details-marker{display:none}
#info summary::after{content:'';flex:0 0 auto;width:8px;height:8px;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(45deg);margin:0 4px 4px 0;transition:transform .2s}
#info details[open] > summary::after{transform:rotate(225deg);margin:4px 4px 0 0}
#info summary .st{display:flex;flex-direction:column;font-size:15px;font-weight:700;color:var(--ink);line-height:1.3}
#info summary .sub{font-size:13px;font-weight:400;color:var(--muted)}
#info .tips{margin-bottom:16px}
#info #openBtn{margin-top:2px}
#info #infoClose{width:100%;justify-content:center}
.stage.dark #info h2,.stage.dark #info h3,.stage.dark #info summary .st,.stage.dark #info .note b,.stage.dark #info .note i,.stage.dark #info code.cmd{color:var(--sink)}
.stage.dark #info .note,.stage.dark #info .note li,.stage.dark #info .src,.stage.dark #info summary .sub{color:var(--smuted)}
.stage.dark #info code{background:#24252B}
.stage.dark #info details{border-color:#2C2D34}
/* recent calls: always 4 slots, empty ones dashed, so nothing shifts as the game starts */
.s-pv.empty{background:transparent!important;border:1.5px dashed var(--sline)!important}
@media (orientation:portrait){
  .stage .s-recent{--pv:min(56px,12vw,calc((30vh - 18px) / 4))}
  .stage .s-recent,.stage.view-board .s-recent{display:flex}
  .stage.view-board .s-recent{height:min(22vh,52vw);--pv:min(44px,10vw,calc((22vh - 18px) / 4))}
}
@media (orientation:portrait) and (min-width:601px){.stage .s-recent{--pv:min(80px,9vw,calc((30vh - 30px) / 4))}}
@media (orientation:landscape){
  .stage .s-recent,.stage.view-board .s-recent{display:flex}
  .stage .s-recent{gap:10px;--pv:min(84px,calc((min(50vh,34vw) - 30px) / 4))}
}
@media (orientation:landscape) and (max-height:520px){.stage .s-recent{gap:5px;--pv:calc((min(46vh,30vw) - 15px) / 4)}}
/* Cards: count line; Called: the calls, newest first */
.s-cgc{margin:0 0 8px;font-size:13px;font-weight:600;color:var(--smuted)}
.s-cgc .star{display:inline-block;width:11px;height:11px;background:var(--outer);-webkit-mask:var(--star) center/contain no-repeat;mask:var(--star) center/contain no-repeat}
.s-cl{display:flex;flex-wrap:wrap;gap:8px;align-content:flex-start;padding:5px 0 0 5px}
.s-cl span{position:relative;display:inline-flex;align-items:center;gap:6px;height:40px;padding:0 10px 0 4px;border-radius:10px;background:color-mix(in srgb,var(--c) 12%,var(--sface));color:var(--sink);font-size:14px;font-weight:600}
.s-cl svg{width:32px;height:32px;flex:0 0 auto}
.s-cl b{position:absolute;left:-5px;top:-5px;min-width:16px;height:16px;padding:0 3px;border-radius:5px;background:var(--c);color:#fff;
  font:900 11px/16px Bitter,Georgia,serif;text-align:center;box-shadow:0 0 0 1.5px var(--sface)}
/* names off (numbers): the letter sits inside the pill, before the picture, like the call itself */
.s-cl span.in{padding-left:5px;gap:5px}
.s-cl span.in b{position:static;flex:0 0 auto;width:24px;height:24px;padding:0;border-radius:6px;font:900 15px/24px Bitter,Georgia,serif;box-shadow:none}
.s-cl small{font-size:11px;color:color-mix(in srgb,var(--smuted) 85%,var(--sink));font-weight:500}   /* a touch darker than muted: it sits on a letter tint */
.stage.dark .s-cl span{background:color-mix(in srgb,var(--c) 26%,var(--sface))}
.stage.dark .s-cl b{color:#fff}
/* Master with names */
.s-mb.named{display:grid;gap:4px;width:100%}
.s-mb.named .h{height:34px;font-size:20px;border-radius:8px}
.s-mb.named .t{flex-direction:column;gap:2px;padding:2px 4px;cursor:pointer;border-radius:10px}
.s-mb.named .t svg{width:auto!important;height:58%!important;max-width:70%}
.s-mb.named.nolabels .t svg{height:80%!important;max-width:86%}
.s-mb.named .t .nm{position:relative;z-index:1;font-size:12px;font-weight:500;line-height:1.1;text-align:center;color:var(--sink)}
.s-mb.named .t:not(.on) svg{opacity:1;filter:none}
.s-mb.named .t.last{box-shadow:inset 0 0 0 2px var(--c)}
.s-mb.named .t:focus-visible{outline:none;box-shadow:0 0 0 3px #fff,0 0 0 5px #2E6DA4}
@media (hover:hover){.s-mb.named .t:hover{border-color:var(--c)}}
.s-mb .t[data-name]{cursor:pointer}
/* picture tip: name plus a Mark / Unmark button */
.s-tip{pointer-events:auto;display:flex;align-items:center;gap:8px;padding:6px 6px 6px 12px;border-radius:12px;background:rgba(30,30,34,.94)}
.s-tip[hidden]{display:none}
.s-tip .tipmark{display:inline-flex;align-items:center;gap:4px;height:32px;padding:0 10px;border:0;border-radius:8px;background:#fff;color:#1E1E22;font:inherit;font-size:13px;font-weight:700;cursor:pointer}
.s-tip .tipmark .i{width:14px;height:14px}
/* Dark Mode covers everything: Controls, Game Setup */
.stage.dark .s-drawer,.stage.dark #info{background:#1B1C21;border-color:#2C2D34;color:var(--sink)}
.stage.dark #info{background:#111216}
.stage.dark #info .panel{background:#1B1C21;border-color:#2C2D34;color:var(--sink)}
.stage.dark .s-drawer h3 .tog,.stage.dark .sname,.stage.dark #info h2,.stage.dark .wins label.ptile{color:var(--sink)}
.stage.dark .shint,.stage.dark #info .note,.stage.dark .sublbl,.stage.dark .field .lbl{color:var(--smuted)}
.stage.dark .srow{border-top-color:#2C2D34}
.stage.dark .s-drawer .dcol{border-bottom-color:#2C2D34}
.stage.dark .chip,.stage.dark .spick,.stage.dark .voice,.stage.dark .qsecs button{background:#24252B;border-color:#3A3B42;color:var(--sink)}
.stage.dark .qsecs button[aria-pressed=true]{background:var(--inner-deep);border-color:var(--inner-deep);color:#fff}
.stage.dark .wins label.ptile{background:#24252B;border-color:#3A3B42}
.stage.dark .wins label.ptile:has(input:checked){background:#17301F;border-color:#45B064}
.stage.dark .wins label.ptile:has(input:checked) .pat rect.on{fill:#45B064}
.stage.dark .wins .pat rect{fill:#3A3B42}.stage.dark .wins .pat rect.on{fill:#8E8A94}
.stage.dark input.switch:not(:checked){background:#3A3B42}
.stage.dark .s-drawer .btn:not(.primary),.stage.dark #info .btn:not(.primary){background:#24252B;border-color:#3A3B42;color:var(--sink)}
.stage.dark .s-drawer .btn.warn{color:#FF9BAC;border-color:#6A2A36}
.stage.dark select,.stage.dark #info select{background:#24252B;border-color:#3A3B42;color:var(--sink)}
.stage.dark #info a{color:#9CC3E8}

/* top bar: title left, after the scene; buttons right; never overlapping */
.stage .s-top .words{padding:0 500px 0 calc(3vw + min(18vw,260px));align-items:flex-start}
.stage .s-top .ttl,.stage .s-hcount{justify-content:flex-start!important}
@media (min-width:601px) and (min-height:521px){.stage .s-top h1{font-size:clamp(24px,2.6vw,44px)}.stage .s-top .ttl span{font-size:clamp(17px,1.75vw,30px)}}
@media (max-width:1100px){.stage .s-top .words{padding-right:236px}}
@media (max-width:600px),(max-height:520px){.stage .s-top .words{padding-left:3vw}}
@media (max-width:600px){.stage .s-top .words{padding-right:172px;padding-left:12px}.stage .s-hcount .pbar{display:none}.stage .s-top h1{font-size:min(22px,5.4vw)}.stage .s-top .ttl span{font-size:min(15px,3.7vw)}.stage .s-top .ttl > *{flex:0 0 auto}}
@media (orientation:landscape) and (max-height:520px){.stage .s-top .words{padding-right:240px}}

.stage .s-call{white-space:nowrap;max-width:100%;overflow:hidden;flex:0 0 auto}   /* never squeezed: the picture gives way (fitHalo) */
/* overflow:hidden must never cut a letter. A fixed 1.05em line box is shorter than most fonts' letters
   (the system font on a Mac reaches well below Inter), so the line box is the font's own height
   (line-height:normal, which covers its g, j, p, q, y), plus a little above for accented capitals
   (Á) and a hair below for ink that overshoots the font's own box. */
.stage .s-call{line-height:normal;padding:.11em 0 .06em}
.stage .s-call > span{flex:0 0 auto}
.stage.dark input[type=range]{accent-color:var(--inner);color-scheme:dark}

/* keyboard list: grouped by keyboard row, compact so it fits a laptop screen */
.help .card{max-height:calc(100vh - 32px);overflow:auto}
.help .kgrp th{text-align:left;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding:12px 0 4px}
.help td{padding:6px 0}
.help td:first-child{white-space:nowrap;padding-right:14px}
.stage.dark .help .kgrp th{color:var(--smuted)}

/* Game Setup button looks "on" while Game Setup is open, like Controls */
/* Dark Mode: the open button stands out with a white outline */
.stage.dark .s-tools #sCtl[aria-expanded=true]{background:#000;border:2px solid #fff;color:#fff}

/* ===================== Tabs panel hidden (the eye): the call takes the whole screen ===================== */
/* Only the eye stays, as a small button in the top-right corner under the top bar; the picture, name
   and fact centre on the screen (the fact keeps its width). On a phone held upright the picture grows
   into the freed height; elsewhere it's already as tall as it can be, so it just moves to the centre. */
.stage:not(.status-on) .s-side{position:absolute;z-index:3;top:calc(var(--stop,80px) + 10px);right:3vw;margin:0;padding:0;
  background:none;border:0;box-shadow:none;overflow:visible;grid-row:auto;grid-column:auto}
.stage:not(.status-on) .s-side > :not(.s-tabs),.stage:not(.status-on) .s-tabs .s-seg{display:none!important}
.stage:not(.status-on) .s-tabs .eye{box-shadow:0 2px 8px rgba(0,0,0,.08)}
@media (orientation:landscape){
  .stage:not(.status-on){grid-template-columns:minmax(0,1fr)}
  .stage:not(.status-on) .s-now{padding-right:3vw}
  .stage:not(.status-on) .s-bar{padding-right:3vw}
  .stage:not(.status-on) .s-recent{justify-self:start}   /* placed beside the picture by placeRecent() */
}
@media (orientation:portrait){   /* upright phone: a bigger picture, and the recent calls become a row under the fact */
  .stage:not(.status-on) .s-main{grid-template-rows:minmax(0,1fr) auto}
  .stage:not(.status-on) .s-halo{width:min(46vh,80vw);height:min(46vh,80vw)}
  .stage:not(.status-on) .s-recent{grid-row:2;justify-self:center;align-self:center;flex-direction:row;height:auto;gap:10px;--pv:min(56px,13vw,6.5vh)}
}

/* ===================== Header polish ===================== */
/* phone on its side: the title and pills sit on the buttons' centre line */
@media (orientation:landscape) and (max-height:520px){.stage .s-top .words{align-items:center}}
/* the header scene: full strength, fading out at its right edge into the header (no hard block edge,
   no wash over it). Dark Mode draws the same scene as light grey lines on dark, with no colour. */
.stage .s-top .scene.sl{-webkit-mask-image:linear-gradient(90deg,#000 55%,transparent);mask-image:linear-gradient(90deg,#000 55%,transparent)}
.stage .s-top::after{background:none}
.stage.dark .s-top::after{background:none}
.stage .s-top .scene.sl{filter:saturate(1.35) contrast(1.12)}
.stage.dark .s-top .scene.sl{filter:none;opacity:.7}
.stage.dark .s-top .scene.sl *{fill:none!important;stroke:#B9B7C2!important;stroke-width:1.1px!important;vector-effect:non-scaling-stroke}
.stage.dark .s-top .scene.sl [fill^="url(#sky"],.stage.dark .s-top .scene.sl defs *{stroke:none!important}   /* no box round the sky */
/* Header on laptops and TVs: the title and the pills set the height (never less than 12% of the
   screen), so the pills never run into the red line on a short laptop screen. */
@media (orientation:landscape) and (min-height:521px){
  .stage .s-top{height:auto;min-height:clamp(72px,12vh,130px);padding:10px 0;display:flex;flex-direction:column;justify-content:center}
  .stage .s-top .words{height:auto;gap:10px}   /* the trimmed title ends at its baseline: room for "g" and "y" above the pills */
  .stage .s-top h1{line-height:1.1}
}
@media (min-width:601px) and (min-height:521px) and (orientation:landscape){   /* same sizes as before, capped on short screens */
  .stage .s-top h1{font-size:clamp(24px,min(2.6vw,5.2vh),44px)}
  .stage .s-top .ttl span{font-size:clamp(17px,min(1.75vw,3.5vh),30px)}
}
/* Short landscape screens: tabs size to their names ("Winners" needs more than "Cards"), so all four fit */
@media (orientation:landscape) and (max-height:640px){.s-seg button,.s-seg button + button{flex:1 1 auto;padding-left:6px;padding-right:6px}}
/* Phone on its side: the countdown stays inside the left column, words under the bar. */
@media (orientation:landscape) and (max-height:520px){
  .stage .s-bar{min-width:0}
  .stage .s-bar .countdown{flex:1 1 0;min-width:0;max-width:340px;flex-direction:column;align-items:stretch;gap:3px}
  .stage .s-bar .countdown .track{flex:0 0 6px;width:100%}
  .stage .s-bar .countdown .cdText{font-size:12px;line-height:1.2;text-align:center;overflow:hidden;text-overflow:ellipsis}
  .stage .s-top .ttl{align-items:center}   /* title, subtitle, pills and buttons share one centre line */
  .stage .s-top .ttl,.stage .s-top .ttl>*,.stage .s-hcount{flex-shrink:0}   /* overflow is measured and shrunk by fitTop() */
  .stage .s-top .words{padding-right:calc(var(--toolsw,160px) + 2vw + 14px)}   /* only the room the buttons use */
  .stage .s-bar .kh{display:none}            /* key hints give their room to the countdown here */
  .stage .s-bar .btn.primary{min-width:120px}
  .stage .s-bar .countdown{min-width:84px}
  .s-seg button,.s-seg button + button{padding:4px 5px;font-size:12px}
  .stage .s-bar{justify-content:safe center}   /* if it ever overflows, never off the left edge */
}
@media (orientation:landscape) and (max-height:520px) and (max-width:700px){   /* small phones */
  .stage .s-bar{gap:6px}
  .stage .s-bar .btn.primary{min-width:0;padding-left:10px;padding-right:10px;white-space:nowrap;flex:0 0 auto}
  .stage .s-bar .btn.iconbtn{width:40px;min-width:40px}
  .stage .s-bar .countdown{min-width:60px}
  .stage .s-bar .countdown .cdText{font-size:11px}
}
@media (orientation:landscape) and (max-height:520px) and (max-width:600px){   /* the very smallest phones */
  .stage .s-bar .btn.primary{font-size:15px}
  .s-seg button,.s-seg button + button{font-size:11px;padding:4px 4px}
  .stage .s-bar .countdown{min-width:48px}
}
/* Header text is centred by its letters, not its line box: Lora leaves more room above its capitals
   than below the baseline, which put the title about 1.5 px above the buttons' centre line. Trimming
   the box to cap height and baseline centres what you see. (Older browsers keep the old look.) */
@supports (text-box: trim-both cap alphabetic){
  .stage .s-top h1,.stage .s-top .ttl span,.stage .s-hcount .pt{text-box:trim-both cap alphabetic}
}
/* All called: Undo is the big green Hold for Reset button, Call Next a small white one (doneBar) */
#sUndo .ur,#sUndo .ux{display:none}
.stage .s-bar.done #sUndo .uu{display:none}
.stage .s-bar.done #sUndo .ur{display:inline-flex}
.stage .s-bar.done #sUndo .ux{display:flex;flex-direction:column;align-items:center;line-height:1.1;min-width:0}
#sUndo .ul{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
#sUndo .usub{font-size:12px;font-weight:500;opacity:.85;margin-top:3px;white-space:nowrap}
.stage .s-bar.done #sUndo{background:#1E7B3A;border-color:#1E7B3A;color:#fff}
@media (hover:hover){.stage .s-bar.done #sUndo:hover{background:#196832;border-color:#196832}}
.stage .s-bar.done #sUndo::after{background:rgba(255,255,255,.28)}
.stage .s-bar.done #sNext{flex:0 0 auto;min-width:0;width:auto;align-self:stretch;padding:0 18px;font-size:16px;font-weight:600;background:var(--sface);border:1px solid var(--sline);color:#A3A3AB;box-shadow:none}
.stage .s-bar.done #sNext .nsub,.stage .s-bar.done #sNext .kh{display:none}
.stage.dark .s-bar.done #sUndo{background:#2E9A4F;border-color:#2E9A4F}
.stage.dark .s-bar.done #sNext{color:#5A5960;border-color:#26272D;background:#17181C}
@media (max-width:600px),(max-height:520px){.stage .s-bar.done #sNext{padding:0 12px;font-size:15px}}
@media (orientation:landscape) and (max-height:520px){.stage .s-bar.done #sUndo{padding-top:3px;padding-bottom:3px}#sUndo .usub{font-size:11px;margin-top:1px}}   /* same fit as Call Next's two lines in 44px */
/* Start screen: an old game was set aside (freshIfOld); Restore brings it back */
.s-restore{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:clamp(14px,1vw,18px);color:var(--smuted);margin-top:.6vh}
.s-restore .btn{min-height:36px;padding:0 12px;font-size:14px;white-space:nowrap;background:var(--sface);border-color:var(--sline);color:var(--sink)}
.stage .s-now .s-restore svg{width:16px;height:16px;flex:none}
.s-restore .rx{display:none}.s-restore .btn{max-width:100%}
@media (hover:hover){.s-restore .btn:hover{background:var(--schip);border-color:var(--sline)}}
/* phones: the button alone ("Restore Last Game"), so the board keeps its room */
@media (orientation:portrait){.s-restore{justify-content:center;margin-top:0}.s-start.has-restore .s-startl,.s-restore .rt,.s-restore .r1{display:none}.s-restore .rx{display:inline}.s-restore .btn{min-height:32px}}
@media (orientation:landscape) and (max-height:520px){.s-restore{margin-top:0}.s-start.has-restore .s-startl,.s-restore .rt,.s-restore .r1{display:none}.s-restore .rx{display:inline}.s-restore .btn{min-height:32px;padding:3px 10px;white-space:normal;text-align:left;line-height:1.1;font-size:13px}}   /* every pixel of height counts: the button alone */
/* ---------- Player card, round 2: Options menu, two cards sideways, fit, stronger marks ---------- */
body.player .player{display:flex;flex-direction:column;position:relative}
.player .p-side{display:contents}
.player .p-top{order:0;margin-bottom:8px}.player .p-cards{order:1}.player .p-bingo{order:2}.player .p-note{order:3}
.player .p-cbtns{display:flex;gap:6px;flex:0 0 auto}
.player .p-cbtns .btn{min-height:44px;white-space:nowrap;gap:0}
.player #pMenuBtn{width:44px;height:44px;min-height:44px}
.player #pMenuBtn .lbl{display:none}
.player #pMenuBtn.on{background:var(--ink);border-color:var(--ink);color:#fff}
.player .p-win{line-height:1.2}
/* upright with two cards: the card buttons are tabs, and only the chosen card shows */
.player.two .p-cbtns{gap:0;background:var(--chip,#ECEAE5);border-radius:12px;padding:3px}
.player.two .p-cbtns .btn{min-height:38px;padding:0 12px;border:0;background:transparent;box-shadow:none;color:var(--muted)}
.player.two .p-cbtns .btn.cur{background:var(--surface,#fff);color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.12)}
.player.two .p-cbtns .cl{display:none}
.player.two[data-cur="0"] #pCard2,.player.two[data-cur="1"] #pCard{display:none}
.player .p-card:empty{display:none}
/* marked squares: a clear tint of the letter's colour, its colour as a border, and the check */
.player .pc-cell{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
.player .pc-cell.on{background:color-mix(in srgb,var(--c) 42%,white);box-shadow:inset 0 0 0 3px var(--c)}
.player .pc-cell.on::after{opacity:.4}
.player .pc-cell.win{background:color-mix(in srgb,var(--fo) 40%,white);box-shadow:inset 0 0 0 4px var(--fo)}
.player .p-note{transition:color .2s}
.player .p-note.nudge{color:var(--ink);font-weight:700}
.player.nohead .pc-top,.player.nohead .pc > svg.scene{display:none}
/* Card Options */
.p-menu{position:absolute;top:62px;right:10px;z-index:225;width:min(300px,calc(100vw - 20px));max-height:calc(100dvh - 72px);overflow:auto;background:var(--surface,#fff);border:1px solid var(--line);border-radius:16px;padding:8px;box-shadow:0 14px 36px rgba(0,0,0,.18);display:flex;flex-direction:column;gap:6px}
.p-menu[hidden]{display:none}
.p-menu .p-mrow{width:100%;justify-content:flex-start;min-height:48px;gap:10px;padding:0 12px;text-align:left}
.p-menu .srow{border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin:0;gap:10px}
.p-menu .srow .sname{font-weight:600;font-size:14px}.p-menu .srow .shint{font-size:12px}
.p-menu #pClear{justify-content:flex-start}
@media (orientation:portrait){.player .p-land{display:none!important}}
/* sideways: a narrow strip on the left, the cards fill the rest of the height (no scrolling) */
@media (orientation:landscape){
  body.player{overflow:hidden}
  body.player .player.has-card{display:grid;grid-template-columns:auto minmax(0,1fr);gap:10px;max-width:none;height:100vh;height:100dvh;box-sizing:border-box;padding:8px 10px calc(8px + env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left))}
  .player .p-side{display:flex;flex-direction:column;gap:8px;width:150px;min-height:0;overflow:auto}
  .player .p-top{flex-direction:column;align-items:stretch;margin:0;gap:8px}
  .player .p-cbtns{flex-direction:column}
  .player.two .p-cbtns{flex-direction:column;gap:0;background:none;padding:0}
  .player.two .p-cbtns{gap:6px}
  .player.two .p-cbtns .btn{min-height:44px;border:1px solid var(--line);background:var(--surface,#fff);color:var(--ink);box-shadow:none}
  .player.two .p-cbtns .cl{display:inline}
  .player.two[data-cur="0"] #pCard2,.player.two[data-cur="1"] #pCard{display:block}
  .player .p-win{text-align:left;flex:none;font-size:12px}
  .player #pMenuBtn{width:100%;gap:8px}
  .player #pMenuBtn .lbl{display:inline}
  .player .p-bingo{margin:0;font-size:16px;padding:10px;border-radius:12px}
  .player .p-bingo small{font-size:12px}
  .player .p-note{margin:auto 0 0;text-align:left;font-size:12px}
  .player .p-cards{display:flex;gap:12px;align-items:center;justify-content:center;min-width:0;min-height:0;height:100%}
  .player .p-card{flex:none}
  .player .pc > svg.scene{height:24cqw}
  .player .pc.scened .pc-top{min-height:15cqw}
  .player .pc-top{min-height:11cqw}
  .player .pc-ttl{font-size:7cqw}.player .pc-ttl2{font-size:4.6cqw}
  .p-menu{position:fixed;top:10px;right:auto;left:170px}
}
@media (orientation:landscape) and (max-height:430px){   /* phone sideways: a tighter strip */
  .player .p-side,.player .p-top{gap:6px}
  .player .p-cbtns .btn,.player #pMenuBtn{min-height:38px;height:38px}
  .player.two .p-cbtns .btn{min-height:38px}
  .player .p-bingo{font-size:14px;padding:8px}
  .player .p-bingo small{font-size:11px}
  .player .p-bingo:not([hidden]) ~ .p-note{display:none}   /* BINGO matters more than the how-to */
}
</style></head>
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
"""
