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
import urllib.parse

from .planner import LETTERS, card_rows

# UI icons: 24x24 line icons (stroke = currentColor), so they match the text
# colour and look the same on every device (emoji/symbol glyphs don't).
UI_ICONS = {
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
                   "icons": {n: theme.icon_svg(n, cfg["finish"]) for n in names},
                   "scenes": [theme.scene_svg(sc, f"{theme.slug}_{i}", cfg["finish"]) for i, sc in enumerate(scenes)],
                   "scene_names": scenes},
        "id": f"{theme.slug}/{set_name or 'unsaved'}",
        "label": set_name or "Unsaved set",
        "theme": theme.slug, "theme_name": theme.meta.get("name", theme.slug),
        "title": cfg["title"], "subtitle": cfg["subtitle"],
        "free_space": cfg["free_space"], "free_top": cfg["free_top"], "free_bottom": cfg["free_bottom"],
        "finish": cfg["finish"], "scenes": list(cfg["scenes"]) if cfg["header_picture"] else [],
        "letters": list(LETTERS), "letter_colors": look["letter_colors"],
        "colors": {k: look[k] for k in ("frame_outer", "frame_inner", "title_color", "subtitle_color")},
        "columns": groups,
        "cards": [[cell for row in card_rows(c, cfg["free_space"]) for cell in row] for c in cards],
    }


def _theme_block(theme, games):
    """Pictures and header scenes for one theme, kept per art style ("finish"), so sets of the
    same theme drawn in different styles each show their own look (matching their PDFs)."""
    art = {}
    for g in games:
        f = g.get("finish", "color")
        a = art.setdefault(f, {"icons": {}, "scenes": {}})
        for L in g["letters"]:
            for n in g["columns"][L]:
                if n not in a["icons"]:
                    a["icons"][n] = theme.icon_svg(n, f)
        for s in g.get("scenes", []):
            if s in theme.scenes and s not in a["scenes"]:
                a["scenes"][s] = theme.scene_svg(s, f"{theme.slug}_{f}_{len(a['scenes'])}", f)
    return {"name": theme.meta.get("name", theme.slug), "art": art}


def caller_html(games_by_theme, library=False, source=None, page_dir="", pwa=False):
    """games_by_theme: list of (Theme, [game_data, ...]). library=True shows the Theme/Version picker.
    source: {"repo": url or None, "updated": "YYYY-MM-DD"} shown in the page's Source line."""
    data = {"themes": {}, "games": [], "library": library, "source": source or {}, "page_dir": page_dir, "pwa": pwa}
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
    return (html.replace("__HEAD__", head).replace("__CK__", _mask(UI_ICONS["check"])).replace("__STAR__", STAR_MASK)
                .replace("__ICONS__", json.dumps(UI_ICONS)).replace("__DATA__", payload).replace("__TITLE__", title))


FAVICON = '<link rel="icon" href="__FAV__">\n'
PWA_HEAD = ('<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#C8102E">\n'
            '<link rel="apple-touch-icon" href="app/apple-touch-icon.png">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Bingo Caller">\n')


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>__TITLE__</title>
__HEAD__<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bitter:wght@900&family=Lora:wght@700&family=Poppins:wght@400;500;600;700&display=swap">
<style>
:root{--ck:__CK__;--star:__STAR__;color-scheme:light;--ink:#2b2b2b;--muted:#5f5f6a;--line:#e3e3ea;--bg:#fafafb;--outer:#C8102E;--inner:#1E7B3A;--title:#C8102E;--subtitle:#1E7B3A}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
body{margin:0;font-family:Poppins,"Segoe UI",system-ui,sans-serif;color:var(--ink);background:var(--bg)}
.hcount{display:none}
.hero{background:#fff;border-bottom:3px solid var(--outer);padding:12px 16px}
.banner{position:relative;max-width:820px;height:190px;margin:0 auto;border-radius:14px;overflow:hidden;border:2px solid var(--line);background:#fff}
.banner .scene{position:absolute;inset:0;width:100%;height:100%}
.banner .words{position:relative;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-shadow:0 0 6px #fff,0 0 12px #fff,0 0 3px #fff}
.banner h1{margin:0;font-family:Lora,Georgia,serif;font-size:42px;line-height:1;color:var(--title)}
.banner .sub{font-family:Lora,Georgia,serif;font-size:24px;color:var(--subtitle);font-weight:700}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:10px 22px;background:#fff;border-bottom:1px solid var(--line)}
.pick{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end;margin-bottom:8px}
.pick select{max-width:100%}.pick .field{min-width:0;flex:1 1 140px}.pick .field:last-child{flex:2 1 220px}
.print h2 + .btns{margin-top:6px}
.field{display:flex;flex-direction:column;gap:3px}
.field .lbl{font-size:12px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.field .val{font-size:15px;font-weight:600;min-height:44px;display:flex;align-items:center}
.info{position:relative;background:#f3f3f7;border-bottom:1px solid var(--line);padding:16px 64px 16px 22px}
.info .closex{position:absolute;top:12px;right:14px}
.info-in{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px;max-width:1240px;align-items:start}
.about .src{margin:0 0 10px;font-size:15px}
.make p,.make li{font-size:15px;line-height:1.45}
.make ol{margin:6px 0 8px;padding-left:22px}
.make details{border-top:1px solid var(--line);padding:8px 0}
.make summary{cursor:pointer;font-size:15px;min-height:28px}
.make a{color:var(--inner);font-weight:600}
.make code{font-size:13px;background:#f1f1f5;padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
.about .src a{color:var(--inner);font-weight:600}
.about p{margin:0 0 10px}
#infoBtn[aria-expanded=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.btn.on{background:#fff4d9;border-color:#b07800;color:#6e4b00}
.print .btns{display:flex;flex-direction:column;gap:8px;margin-top:6px}
.print a.btn{justify-content:flex-start;text-align:left;gap:12px;padding:10px 14px}
.print a.btn .i{width:22px;height:22px;color:var(--inner)}
.print a.btn small{display:block;font-weight:500;color:var(--muted);font-size:13px}
.print .folder{display:inline-flex;align-items:center;gap:6px;margin-top:10px;font-size:14px;color:var(--inner);font-weight:600}
.print .note{font-size:13px;color:var(--muted);margin-top:8px}
.bar .count{margin-left:auto;font-weight:600;color:var(--muted)}
.pick select{width:100%;font:inherit;font-size:15px;color:var(--ink);background:#fff;border:1.5px solid #c6c6d0;border-radius:8px;padding:7px 10px;min-height:44px}
main{display:grid;grid-template-columns:minmax(300px,380px) minmax(0,1fr);gap:18px;padding:18px 22px;align-items:start}
.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px}
.current{text-align:center}
.current .big{width:220px;height:220px;margin:4px auto 0;display:block}
.current .call{font-size:30px;font-weight:700;margin-top:4px;min-height:44px}
.current .call b{font-family:Bitter,Georgia,serif;font-weight:900;font-size:40px;margin-right:8px}
.current .hint{color:var(--muted);font-size:14px;min-height:20px}
.i{width:1.15em;height:1.15em;flex:0 0 auto;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
/* Buttons: one filled primary action, outlined secondary, quiet ghost */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;font:inherit;font-size:15px;font-weight:600;color:var(--ink);background:#fff;border:1.5px solid #c6c6d0;border-radius:10px;padding:9px 14px;cursor:pointer;min-height:44px;text-decoration:none;line-height:1.2;transition:background .15s,border-color .15s,color .15s}
.btn:hover{background:#f4f4f7;border-color:#8b8b97}
.btn:active{transform:translateY(1px)}
.btn.primary{background:var(--inner);border-color:var(--inner);color:#fff;font-size:19px;font-weight:700;width:100%;padding:14px;box-shadow:0 3px 0 color-mix(in srgb,var(--inner) 65%,black)}
.btn.primary:hover{background:color-mix(in srgb,var(--inner) 88%,white);border-color:var(--inner)}
.btn.primary:active{box-shadow:0 1px 0 color-mix(in srgb,var(--inner) 65%,black);transform:translateY(2px)}
.btn.ghost{background:transparent;border-color:transparent;color:var(--muted)}
.btn.ghost:hover{background:#ececf1;color:var(--ink)}
.btn.warn{color:var(--outer);border-color:color-mix(in srgb,var(--outer) 40%,white)}
.rl{display:inline-grid}.rl > span{grid-area:1/1;text-align:center}
#reset .rb,#reset.armed .ra{visibility:hidden}#reset.armed .rb{visibility:visible}
#reset.armed{background:var(--outer);border-color:var(--outer);color:#fff}
/* Pause button: hover shows what a click will do - red to pause, green to resume */
@media (hover:hover){
  .pausebtn:not(:disabled):not(.on):hover{background:#fdeaea;border-color:#c62828;color:#b71c1c}
  .pausebtn.on:not(:disabled):hover{background:#e6f4e8;border-color:#2e7d32;color:#1b5e20}
}
.btn.warn:hover{background:color-mix(in srgb,var(--outer) 7%,white);border-color:var(--outer)}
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
.mini .lh{aspect-ratio:auto;font-family:Bitter,Georgia,serif;font-weight:900;font-size:18px;color:#fff;border:none;padding:2px 0}
.mini .hit{background:color-mix(in srgb,var(--inner) 22%,white)}
.mini .win{background:color-mix(in srgb,var(--outer) 30%,white)}
.mini .free{font-weight:800;color:var(--inner);font-size:12px}
.verdict{font-weight:700;margin-top:8px;min-height:22px;display:flex;gap:6px;align-items:flex-start}
.verdict .i{width:20px;height:20px;margin-top:1px}
.wins label{font-size:15px;display:flex;align-items:center;gap:8px;min-height:32px}
.wins small{color:var(--muted);font-size:13px}
.cg-head{display:flex;justify-content:space-between;align-items:baseline;margin:12px 0 4px;font-size:12px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.cg-head #cgCount{text-transform:none;letter-spacing:0;font-size:13px}
.cardgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(38px,1fr));gap:4px}
.cardgrid button{font:inherit;font-size:13px;font-weight:600;color:var(--ink);background:#fff;border:1.5px solid #cfcfd8;border-radius:6px;min-height:34px;padding:0;cursor:pointer}
.cardgrid button:hover{border-color:var(--ink)}
.cardgrid button.win{background:var(--outer);border-color:var(--outer);color:#fff}
.cardgrid button.win::after,.star{content:"";display:inline-block;width:10px;height:10px;margin-left:3px;vertical-align:0;background:currentColor;-webkit-mask:var(--star) center/contain no-repeat;mask:var(--star) center/contain no-repeat}
.cardgrid button.sel{outline:3px solid var(--inner);outline-offset:1px}
@keyframes flash{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}
.cardgrid button.new{animation:flash .5s ease-in-out 3}
@media (prefers-reduced-motion:reduce){.cardgrid button.new{animation:none}}
/* collapsible sections (triangle) */
.tog{font:inherit;color:inherit;letter-spacing:inherit;text-transform:inherit;background:none;border:0;padding:2px 4px 2px 0;margin:0;cursor:pointer;display:inline-flex;align-items:center;gap:6px;min-height:28px;border-radius:6px}
@media (hover:hover){.tog:hover{color:var(--ink)}}
.tog .tri{width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;border-top:6px solid currentColor;transition:transform .15s}
.tog[aria-expanded=false] .tri{transform:rotate(-90deg)}
.current h2 .tog{margin:0 auto}
main > section:first-child{display:flex;flex-direction:column;gap:14px}
.panel.sect{padding:10px 16px 14px}
.panel.sect h2{margin:2px 0 6px}
.secbody .row:first-child{margin-top:4px}
.callrow{display:flex;gap:10px;align-items:stretch;margin-top:12px}
.callrow .btn.primary{flex:1;width:auto;font-size:18px;padding:11px 14px}
.btn.iconbtn{width:52px;padding:0;flex:0 0 auto}
.btn.iconbtn .i{width:22px;height:22px}
.sublbl{font-size:12px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:6px 0 2px}
.wins{display:flex;flex-direction:column;gap:2px}
.wins label{font-size:15px;display:flex;align-items:center;gap:8px;min-height:32px}
.wins small{color:var(--muted);font-size:13px}
.presenter-only{display:none}
.s-drawer .presenter-only{display:flex}
/* auto-call countdown */
.countdown{margin-top:10px;font-size:13px;font-weight:600;color:var(--muted);text-align:left}
.countdown .track{height:6px;border-radius:99px;background:#ececf1;overflow:hidden;margin-bottom:4px}
.countdown .fill{height:100%;width:0;background:var(--inner);border-radius:99px}
.countdown.paused .fill{background:#c9a24a}
/* winners log */
.winlog{list-style:none;margin:6px 0 0;padding:0;display:flex;flex-direction:column;gap:4px;max-height:220px;overflow:auto}
.winlog li{display:flex;align-items:center;gap:8px;font-size:14px;padding:6px 8px;border-radius:8px;background:#f6f6f9;cursor:pointer}
.winlog li:hover{background:#ececf1}
.winlog .callno{font-weight:700;color:var(--muted);font-size:12px;min-width:58px}
.winlog .card{font-weight:700;color:var(--outer)}
.winlog .tie{margin-left:auto;font-size:11px;font-weight:700;color:#6e4b00;background:#fff4d9;border:1px solid #e8c879;border-radius:99px;padding:1px 7px}
.optline{font-size:14px;display:flex;align-items:center;gap:8px;margin-top:8px;color:var(--muted)}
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
.stage .s-top span{font-family:Lora,Georgia,serif;font-weight:700;font-size:clamp(18px,2.6vw,34px);color:var(--subtitle)}
.stage .s-main{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,26vw);gap:2vw;padding:2vh 3vw;min-height:0}
.stage .s-now{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:0;text-align:center}
.stage .s-now svg{width:min(48vh,40vw);height:min(48vh,40vw)}
.stage .s-call{font-weight:700;font-size:clamp(34px,5.6vw,92px);text-wrap:balance;line-height:1.05;margin-top:1vh}
.stage .s-call b{font-family:Bitter,Georgia,serif;font-weight:900;margin-right:.25em}
.stage .s-wait{font-size:clamp(28px,4vw,60px);color:var(--muted);font-weight:600}
.stage .s-side{display:flex;flex-direction:column;gap:1.2vh;min-height:0;overflow:hidden}

.stage .s-side h3{margin:0;font-size:clamp(14px,1.4vw,20px);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.stage .s-prev{display:flex;align-items:center;gap:12px;background:#f6f6f9;border-radius:12px;padding:8px 12px;font-size:clamp(16px,1.6vw,26px);font-weight:600}
.stage .s-prev svg{width:clamp(36px,4vw,64px);height:clamp(36px,4vw,64px);flex:0 0 auto}
.stage .s-prev b{font-family:Bitter,Georgia,serif;font-weight:900}
.stage .s-count{font-size:clamp(16px,1.6vw,24px);font-weight:700;color:var(--muted)}
.stage .s-bar{display:flex;align-items:center;gap:12px;padding:12px 3vw;border-top:1px solid var(--line);background:#fafafb}
.stage .s-bar .btn.primary{width:auto;min-width:220px}
.stage .s-bar .countdown{flex:1;margin:0;max-width:420px}
.stage .s-bar .btn.iconbtn{width:56px}
#sCtl[aria-expanded=true]{background:var(--ink);border-color:var(--ink);color:#fff}
#sCtl .chev{transition:transform .2s}#sCtl[aria-expanded=true] .chev{transform:rotate(180deg)}
.stage .s-top{z-index:6}
/* while presenting, the "Called ... Undo" banner sits above the presenter's button bar */
body.presenting .snack{bottom:calc(var(--sbar,70px) + 14px)}
/* presenter controls drawer: the real controls are moved in here while presenting */
/* controls drawer: drops down from the header and floats OVER the content (keeps the panel's full height) */
.s-drawer{position:absolute;z-index:5;top:var(--stop,110px);right:2vw;width:min(780px,96vw);max-height:calc(100% - var(--stop,110px) - 90px);overflow:auto;
  background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 40px rgba(0,0,0,.22);padding:14px 52px 16px 18px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px 26px}
.s-drawer .dx{position:absolute;top:8px;right:8px}
.s-drawer h3{margin:0 0 6px;font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.s-drawer label{font-size:15px;display:flex;align-items:center;gap:6px}
.s-drawer .row{margin-top:8px}
.s-drawer .voice{margin-top:8px}
.s-drawer .secbody[hidden]{display:block!important}     /* show settings here even if collapsed in the normal view */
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
.s-cg div.win{background:var(--outer);border-color:var(--outer);color:#fff}
.s-cg div.win::after{content:"";display:inline-block;width:9px;height:9px;margin-left:2px;background:currentColor;-webkit-mask:var(--star) center/contain no-repeat;mask:var(--star) center/contain no-repeat}
.s-note{font-size:clamp(13px,1.1vw,16px);color:var(--muted);margin:6px 0 0;font-weight:600}
.s-count .bingos{color:var(--outer);white-space:nowrap}
/* while the status panel is showing, "Last called" is compact (3 items) to give it room */
.stage.status-on .s-prev{padding:5px 10px;font-size:clamp(14px,1.3vw,21px);gap:10px}
.stage.status-on .s-prev svg{width:clamp(28px,2.6vw,44px);height:clamp(28px,2.6vw,44px)}
.stage.status-on #sPrev .s-prev:nth-child(n+4){display:none}
#sPrev{display:flex;flex-direction:column;gap:6px}
.stage.view-board .s-side h3,.stage.view-board #sPrev{display:none}   /* the Called board already shows every call */
.s-wl{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:5px}
.s-wl li{display:flex;align-items:center;gap:10px;background:#f6f6f9;border-radius:10px;padding:7px 10px;font-size:clamp(14px,1.3vw,20px)}
.s-wl .callno{font-weight:700;color:var(--muted);font-size:.8em;min-width:4.6em}
.s-wl .card{font-weight:700;color:var(--outer)}
.s-wl .tie{margin-left:auto;font-size:.7em;font-weight:700;color:#6e4b00;background:#fff4d9;border:1px solid #e8c879;border-radius:99px;padding:1px 7px}
/* Presenter adapts to the screen's shape automatically (also when a phone/tablet is rotated). */
@media (orientation:portrait){
  .stage .s-main{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);gap:2vh;padding:2vh 4vw}
  .stage .s-now svg{width:min(34vh,72vw);height:min(34vh,72vw)}
  .stage .s-call{font-size:clamp(30px,8.5vw,84px)}
  .stage .s-side{border-top:1px solid var(--line);padding-top:1.5vh}
  .stage .s-side h3{display:none}
  .stage #sPrev{flex-direction:row;flex-wrap:wrap;gap:6px}
  .stage.status-on #sPrev .s-prev:nth-child(n+3){display:none}
  .stage .s-prev{flex:1 1 40%;min-width:0}
  .stage .s-bar{flex-wrap:wrap;gap:8px 10px;padding:10px 4vw calc(10px + env(safe-area-inset-bottom))}
  .stage .s-bar .btn.primary{flex:1 1 auto;min-width:0}
  .stage .s-bar .countdown{flex:1 1 100%;min-width:0;max-width:none;order:3}
  .stage .s-bar .countdown .cdText{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
  .stage .s-top{height:auto;min-height:clamp(64px,9vh,120px);padding:6px 0}
  .stage .s-top .words{padding:0 120px}
  .stage .s-hcount{display:block}
  .stage #sCount{display:none}
  .stage .s-drawer{right:2vw;left:2vw;width:auto}
  .stage.view-board .s-now svg{width:min(24vh,56vw);height:min(24vh,56vw)}   /* Called board needs the room */
  .stage.view-board .s-call{font-size:clamp(26px,7vw,72px)}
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
  .stage .s-side h3,.stage #sPrev{display:none}
  .stage .s-bar{padding:6px 3vw calc(6px + env(safe-area-inset-bottom));gap:8px}
  .stage .s-bar .btn{min-height:40px;padding:6px 12px}
  .stage .s-bar .btn.primary{min-width:160px;padding:8px 14px;font-size:17px}
  .s-seg button{padding:5px 8px;min-height:32px;font-size:12px}
  .stage .s-drawer{padding-top:8px;padding-bottom:8px}
  .stage .s-hcount{display:block;font-size:12px}   /* count moves up into the header */
  .stage .s-top .words{gap:0}
  .stage #sCount{display:none}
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
.h2note{text-transform:none;letter-spacing:0;font-weight:400}
.tog[aria-expanded=false] ~ .h2note{display:none}
.history span{display:inline-flex;align-items:center;gap:5px;padding:2px 9px 2px 3px}
.history span svg{width:22px;height:22px;flex:0 0 auto}
/* 2. undo snackbar */
.snack{position:fixed;left:50%;bottom:20px;transform:translate(-50%,calc(100% + 40px));z-index:210;display:flex;align-items:center;gap:14px;background:rgba(30,30,30,.55);color:#fff;font-size:15px;padding:10px 16px;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.25);visibility:hidden;pointer-events:none;transition:transform .3s ease,visibility 0s linear .3s;max-width:calc(100vw - 24px)}
.snack.show{transform:translate(-50%,0);visibility:visible;transition:transform .3s ease}
.snack b{font-family:Bitter,Georgia,serif}
@media (hover:none) and (pointer:coarse),(max-width:600px){#helpBtn,#sHelp{display:none!important}}   /* keyboard shortcuts: laptops and desktops only */
.checkout{position:relative;margin-top:6px}
.checkout .closex{position:absolute;top:2px;right:0}
.checkout .mini{margin-right:44px}
/* presenter: a card's bingo map pops up over the screen */
.s-card{position:absolute;inset:0;z-index:8;background:rgba(20,20,30,.35);display:flex;align-items:center;justify-content:center;padding:2vh 2vw}
.s-card-in{position:relative;background:#fff;border-radius:16px;box-shadow:0 18px 40px rgba(0,0,0,.25);padding:14px 18px 16px;max-height:100%;overflow:auto;display:flex;flex-direction:column;align-items:center}
.s-card-in h3{margin:0 44px 4px;font-size:clamp(18px,2.2vw,28px);color:var(--ink)}
.s-card-in .closex{position:absolute;top:8px;right:8px}
.s-card .mini{width:min(62vh,86vw);max-width:none;margin-top:6px}
.s-card .mini div{font-size:clamp(9px,1.3vh,14px)}
.s-card .mini .lh{font-size:clamp(18px,3vh,32px)}
.s-card .verdict{font-size:clamp(15px,1.6vw,22px);justify-content:center;text-align:center}
@media (orientation:landscape) and (max-height:520px){.s-card .mini{width:min(56vh,60vw)}.s-card .mini div{font-size:8px}.s-card .mini div svg{width:72%;height:72%}}
.s-cg div[data-no],.s-wl li[data-no]{cursor:pointer}
/* Called board with many pictures per letter: in landscape the board takes half the screen */
@media (orientation:landscape){
  .stage.wide-board{--sidew:minmax(0,48vw)!important}
  .stage.wide-board .s-now svg{width:min(40vh,26vw);height:min(40vh,26vw)}
  .stage.wide-board .s-call{font-size:clamp(24px,3.6vw,64px)}
}
.s-mb .t{cursor:pointer}
.s-mb2{display:flex;align-items:flex-start}
.s-tip{position:fixed;z-index:9;pointer-events:none;background:rgba(30,30,30,.85);color:#fff;font-weight:700;font-size:15px;padding:5px 10px;border-radius:8px;white-space:nowrap;transform:translate(-50%,calc(-100% - 6px));box-shadow:0 4px 12px rgba(0,0,0,.2)}
.s-tip b{font-family:Bitter,Georgia,serif;font-weight:900;margin-right:4px}
.s-cg div[data-no]:hover{border-color:var(--ink)}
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
.help kbd{display:inline-block;min-width:30px;text-align:center;font:600 13px/1 Poppins,system-ui,sans-serif;background:#f3f3f7;border:1px solid #cfcfd8;border-bottom-width:2px;border-radius:6px;padding:5px 7px}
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
.mbar{display:none}
@keyframes pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}
.pop{animation:pop .35s ease-out}
@media (prefers-reduced-motion:reduce){.pop{animation:none}}
@media (max-width:600px){
  body{padding-bottom:84px}
  .bar{padding:10px 14px;justify-content:flex-end}.bar .count{display:none!important}
  .hcount{display:block;margin-top:4px;font-size:14px;font-weight:700;color:var(--muted);text-shadow:0 0 6px #fff,0 0 10px #fff}
  .bar .blbl,.bar #stageBtn .blbl{display:none}main{padding:14px 12px;gap:14px}
  .mbar{display:flex;gap:8px;position:fixed;left:0;right:0;bottom:0;z-index:90;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(255,255,255,.96);border-top:1px solid var(--line);box-shadow:0 -6px 20px rgba(0,0,0,.08)}
  .mbar .btn.primary{flex:1;width:auto;padding:12px;font-size:18px}
  .mbar .btn{flex:0 0 auto}
  .current .callrow{display:none}
  .snack{bottom:92px}
  .board{gap:6px}.col .h{font-size:22px}
  .tile{flex-direction:column;gap:2px;padding:6px 2px 5px;text-align:center}
  .tile svg{width:36px!important;height:36px!important}
  .tile .n{font-size:10px!important;line-height:1.1;hyphens:auto;-webkit-hyphens:auto;overflow-wrap:anywhere}
  .tile.on::before{left:calc(50% + 6px)!important;top:28px!important;width:16px!important;height:16px!important}
  .tile.on::after{left:calc(50% + 9px)!important;top:31px!important;width:10px!important;height:10px!important}
}
@media (max-width:900px){main{grid-template-columns:minmax(0,1fr)}.tile .n{font-size:11px}.tile svg{width:32px;height:32px}.tile.on::before{left:28px;top:calc(50% + 1px);width:16px;height:16px}.tile.on::after{left:31px;top:calc(50% + 4px);width:10px;height:10px}.banner{height:150px}.banner h1{font-size:32px}}
</style></head>
<body>
<div class="hero"><div class="banner" id="hero"><div class="words"><h1 id="t"></h1><span class="sub" id="st"></span><span class="hcount" id="heroCount"></span></div></div></div>
<div class="bar">
  <span class="count" id="count"></span>
  <button class="btn ghost round" id="helpBtn" type="button" aria-label="Keyboard shortcuts" title="Keyboard shortcuts (?)">{{i:help}}</button>
  <button class="btn" id="stageBtn" type="button" title="Presenter mode (F)" aria-label="Presenter">{{i:present}}<span class="blbl">Presenter</span></button>
  <button class="btn" id="infoBtn" type="button" aria-expanded="false" aria-controls="info" aria-label="Game setup" title="Game setup (I)">{{i:gear}}<span class="blbl">Game setup</span></button>
</div>
<section class="info" id="info" hidden aria-label="Game setup">
  <button class="btn ghost round closex" id="infoX" type="button" aria-label="Close info">{{i:x}}</button>
  <div class="info-in">
    <div class="panel print">
      <h2 style="margin-top:0">Game setup</h2>
      <span class="pick" id="pick" hidden>
        <label class="field"><span class="lbl">Theme</span><select id="themeSel"></select></label>
        <label class="field"><span class="lbl">Version</span><select id="setSel"></select></label>
      </span>
      <span class="pick" id="fixed" hidden>
        <span class="field"><span class="lbl">Theme</span><span class="val" id="themeVal"></span></span>
        <span class="field"><span class="lbl">Version</span><span class="val" id="setVal"></span></span>
      </span>
      <div class="note">Pick the set that matches the cards you printed. Each set keeps its own calls.</div>
      <div id="installWrap" hidden>
      <h2>Use as an app</h2>
        <button class="btn" id="installBtn" type="button" hidden>{{i:install}}Install app</button>
        <p class="note" id="installNote" style="margin:8px 0 0">In Chrome or Edge, use <b>Install app</b> or the browser menu’s <b>Install</b>; on iPhone or iPad, tap <b>Share → Add to Home Screen</b>. It then opens full-screen and works offline.</p>
      </div>
      <h2>Print this set</h2>
      <div class="btns" id="printBtns"></div>
      <div class="note" id="noPrint" hidden>No PDFs are recorded for this set.</div>
      <a class="folder" id="folderLink" target="_blank" rel="noopener" hidden>View this set’s folder on GitHub{{i:external}}</a>
      <div class="note">Print at “Actual size”. Cards print landscape; turn on background graphics for the calling-card tints.</div>
    </div>
    <div class="panel make">
      <h2 style="margin-top:0">Make your own set</h2>
      <p>Every set is a <b>game.json</b> file (all the cards, the column plan and the pictures) plus printable PDFs. Load any game.json here with <b>Open game file…</b>.</p>
      <details><summary><b>Easiest: ask Claude</b> (any theme, no coding)</summary>
        <p>In Claude, just ask — for example <i>“Use the picture bingo generator to make an Easter set for 25 kids.”</i></p>
        <p class="note">Claude asks a few setup questions (theme, drawing style, difficulty, layout), brainstorms the picture list with you, shows a sample, then makes the PDFs, the game.json and a caller page.</p>
        <p><b>First time?</b> Add the skill to Claude once:</p>
        <ol>
          <li>Download the <a id="skillZip" target="_blank" rel="noopener">Picture Bingo skill (.zip)</a>.</li>
          <li>Make sure <b>Settings → Capabilities → Code execution and file creation</b> is on.</li>
          <li>Go to <b>Customize → Skills</b>, click <b>+</b> → <b>Create skill</b> → <b>Upload a skill</b>, and choose the zip.</li>
        </ol>
      </details>
      <details><summary><b>On your own computer</b> (no Claude needed)</summary>
        <ol>
          <li>Download the <a id="repoZip" target="_blank" rel="noopener">BingoGenerator project</a> (Code → Download ZIP) and unzip it.</li>
          <li>Install Python 3.9+ and Google Chrome.</li>
          <li>In a terminal in that folder, run:<br><code id="cmdEx">python3 generate.py build --theme christmas --cards 40 --card-seed 7 --save-as my-set</code></li>
        </ol>
        <p class="note">Your files appear in <code id="pathEx">library/christmas/generations/my-set/</code>: cards.pdf, caller_legend.pdf, caller.html and game.json. Change <code>--card-seed</code> for a new set of cards; run <code>python3 generate.py build --help</code> for every option. New themes need new pictures drawn in code, which is where the Claude route is much faster.</p>
      </details>
    </div>
    <div class="panel about">
      <h2 style="margin-top:0">About these games</h2>
      <p class="src" id="source"></p>
      <div id="openWrap" hidden>
        <p class="note">Have a set that isn’t listed? Load its <b>game.json</b> — yours, or one someone shared.</p>
        <button class="btn" id="openBtn" type="button">{{i:upload}}Open game file…</button>
        <input type="file" id="file" accept=".json,application/json" hidden>
      </div>
      <p class="note"><b>Tips:</b> Spacebar (or N) calls the next picture · press <b>?</b> for all keyboard shortcuts · <b>F</b> opens Presenter mode for a TV or projector (Esc exits) · click any picture on the board to mark it by hand · New game needs two taps · choose Line, Four Corners and/or Cover All under Game settings; the Winners list shows who won first.</p>
      <button class="btn" id="infoClose" type="button" style="margin-top:6px">Done</button>
    </div>
  </div>
</section>
<main>
  <section>
    <div class="panel current">
      <div id="bigwrap"></div>
      <div class="call" id="call"></div>
      <div class="hint" id="hint"></div>
      <div class="callrow">
        <button class="btn primary" id="next" type="button">Call next</button>
        <button class="pausebtn btn iconbtn" id="pause" type="button" aria-pressed="false" aria-label="Pause auto-call" title="Pause / resume auto-call (P)" disabled>{{i:pause}}</button>
        <button class="btn iconbtn" id="nUndo" type="button" aria-label="Undo last call" title="Undo last call (U)" disabled>{{i:undo}}</button>
      </div>
      <div class="countdown" id="cd" hidden><div class="track"><div class="fill"></div></div><span class="cdText"></span></div>
    </div>
    <div class="panel sect">
      <h2><button type="button" class="tog" data-sec="call" aria-expanded="true"><span class="tri"></span>Call settings</button></h2>
      <div class="secbody" id="callBody">
        <div class="row">
          <label><input type="checkbox" id="auto"> Auto-call every</label>
          <input type="range" id="secs" min="3" max="15" value="6" aria-label="Seconds between calls"><span id="secsv">6s</span>
        </div>
        <div class="row">
          <label><input type="checkbox" id="speak" checked> Read calls aloud</label>
          <button class="btn ghost sm" id="voiceBtn" type="button" aria-expanded="false" aria-controls="voice">{{i:sliders}}Voice</button>
        </div>
        <div class="voice" id="voice" hidden>
          <label>Voice<select id="voiceSel"><option value="">Browser default</option></select></label>
          <label>Speed<span class="rng"><input type="range" id="rate" min="0.6" max="1.3" step="0.05" value="0.9"><span id="rateV">0.9×</span></span></label>
          <label>Pause between letter and picture<span class="rng"><input type="range" id="gap" min="0.2" max="1.5" step="0.1" value="0.5"><span id="gapV">0.5 s</span></span></label>
          <div><button class="btn sm" id="voiceTest" type="button">{{i:volume}}Test voice</button></div>
        </div>
      </div>
    </div>
    <div class="panel sect">
      <h2><button type="button" class="tog" data-sec="game" aria-expanded="true"><span class="tri"></span>Game settings</button></h2>
      <div class="secbody" id="gameBody">
        <div class="sublbl">Win with</div>
        <div class="wins" id="winsBox">
          <label><input type="checkbox" id="winLine" checked> Line <small>row, column or diagonal</small></label>
          <label><input type="checkbox" id="winCorners"> Four Corners</label>
          <label><input type="checkbox" id="winAll"> Cover All <small>every square</small></label>
        </div>
        <label class="optline"><input type="checkbox" id="chime" checked> {{i:bell}} Chime and banner when a card gets bingo</label>
        <label class="optline presenter-only"><input type="checkbox" id="sShowCount" checked> Show bingo count in presenter mode</label>
        <div class="row">
          <button class="btn" id="undo" type="button">{{i:undo}}Undo last call</button>
          <button class="btn warn" id="reset" type="button" aria-label="New game">{{i:restart}}<span class="rl"><span class="ra">New game</span><span class="rb">Clear Boards?</span></span></button>
        </div>
      </div>
    </div>
    <div class="panel sect">
      <h2><button type="button" class="tog" data-sec="history" aria-expanded="true"><span class="tri"></span>Called so far</button></h2>
      <div class="history" id="history"></div>
    </div>
    <div class="panel checker">
      <h2 style="margin-top:0"><button type="button" class="tog" data-sec="check" aria-expanded="true"><span class="tri"></span>Check a card</button></h2>
      <div id="checkBody">
      <div class="cg-head"><button type="button" class="tog" data-sec="cards" aria-expanded="true"><span class="tri"></span>All cards</button><span id="cgCount"></span></div>
      <div class="cardgrid" id="cardgrid" role="group" aria-label="All cards — click one to check it"></div>
      <div id="winWrap" hidden>
        <div class="cg-head"><button type="button" class="tog" data-sec="winners" aria-expanded="true"><span class="tri"></span>Winners, in order</button><span id="winCount"></span></div>
        <ol class="winlog" id="winlog"></ol>
      </div>
      <div class="row" style="margin-top:8px"><label for="cardno">Card #</label><input id="cardno" type="number" min="1"><button class="btn" id="check" type="button">Check card</button></div>
      <div class="checkout" id="checkOut" hidden><button class="btn ghost round closex" id="checkX" type="button" aria-label="Close this card">{{i:x}}</button><div id="mini"></div><div class="verdict" id="verdict"></div></div>
      </div>
    </div>

  </section>
  <section class="panel">
    <h2 style="margin-top:0"><button type="button" class="tog" data-sec="board" aria-expanded="true"><span class="tri"></span>Master board</button> <span class="h2note">— click a picture to mark or unmark it by hand</span></h2>
    <div class="board" id="board"></div>
  </section>
</main>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<div class="sr" id="live" aria-live="assertive"></div>
<div class="snack" id="snack" role="status"><span id="snackText"></span></div>
<div class="mbar" id="mbar"><button class="btn primary" id="mNext" type="button">Call next</button><button class="pausebtn btn iconbtn" id="mPause" type="button" aria-label="Pause auto-call" disabled>{{i:pause}}</button><button class="btn iconbtn" id="mUndo" type="button" aria-label="Undo last call">{{i:undo}}</button></div>
<div class="help" id="help" hidden role="dialog" aria-modal="true" aria-label="Keyboard shortcuts">
  <div class="card">
    <button class="btn ghost round closex" id="helpX" type="button" aria-label="Close">{{i:x}}</button>
    <h3>Keyboard shortcuts</h3>
    <table>
      <tr><td><kbd>Space</kbd> or <kbd>N</kbd></td><td>Call the next picture</td></tr>
      <tr><td><kbd>U</kbd></td><td>Undo the last call</td></tr>
      <tr><td><kbd>P</kbd></td><td>Pause / resume auto-call</td></tr>
      <tr><td><kbd>F</kbd></td><td>Presenter mode (TV / projector)</td></tr>
      <tr><td><kbd>I</kbd></td><td>Game setup (set, printing, info)</td></tr>
      <tr><td><kbd>?</kbd></td><td>This list</td></tr>
      <tr><td><kbd>Esc</kbd></td><td>Close presenter, panels and this list</td></tr>
    </table>
  </div>
</div>
<div class="stage" id="stage" hidden role="dialog" aria-label="Presenter mode">
  <div class="s-top" id="sTop">
    <div class="words"><div class="ttl"><h1 id="sT"></h1><span id="sSt"></span></div><div class="s-hcount" id="sCountTop"></div></div>
    <div class="s-tools">
      <button class="btn ghost round" id="sHelp" type="button" aria-label="Keyboard shortcuts" title="Keyboard shortcuts (?)">{{i:help}}</button>
      <button class="btn" id="sCtl" type="button" aria-expanded="false" aria-controls="sDrawer">{{i:sliders}}<span class="lbl">Controls</span> <span class="chev">▾</span></button>
      <button class="btn ghost" id="sExit" type="button" aria-label="Exit presenter">{{i:x}}<span class="lbl">Exit</span></button>
    </div>
  </div>
  <div class="s-drawer" id="sDrawer" hidden>
    <button class="btn ghost round dx" id="sDrawerX" type="button" aria-label="Close controls" title="Close controls">{{i:x}}</button>
    <div class="dcol"><h3>Call settings</h3><div id="dCall"></div></div>
    <div class="dcol"><h3>Game settings</h3><div id="dGame"></div></div>
  </div>
  <div class="s-main">
    <div class="s-now" id="sNow"></div>
    <div class="s-side"><h3>Last called</h3><div id="sPrev"></div><div class="s-count" id="sCount"></div>
      <div class="s-seg" role="group" aria-label="Show"><button type="button" id="sViewCards" aria-pressed="true">All cards</button><button type="button" id="sViewWins" aria-pressed="false">Winners</button><button type="button" id="sViewBoard" aria-pressed="false">Called</button><button type="button" class="eye" id="sEye" aria-pressed="true" aria-label="Hide this panel" title="Show / hide this panel">{{i:eye}}</button></div>
      <div class="s-status" id="sStatus"></div>
    </div>
  </div>
  <div class="s-tip" id="sTip" hidden></div>
  <div class="s-card" id="sCard" hidden role="dialog" aria-modal="true" aria-labelledby="sCardT"><div class="s-card-in"><button class="btn ghost round closex" id="sCardX" type="button" aria-label="Close this card">{{i:x}}</button><h3 id="sCardT"></h3><div id="sCardMini"></div><div class="verdict" id="sCardV"></div></div></div>
  <div class="s-bar">
    <button class="btn primary" id="sNext" type="button">Call next</button>
    <button class="pausebtn btn iconbtn" id="sPause" type="button" hidden aria-label="Pause auto-call" title="Pause / resume auto-call (P)">{{i:pause}}</button>
    <button class="btn iconbtn" id="sUndo" type="button" aria-label="Undo last call" title="Undo last call (U)">{{i:undo}}</button>
    <div class="countdown" id="sCd" hidden><div class="track"><div class="fill"></div></div><span class="cdText"></span></div>
  </div>
</div>
<script>
{
const DATA = __DATA__;
const IC = __ICONS__;
const ic = n => '<svg class="i" viewBox="0 0 24 24" aria-hidden="true">' + IC[n] + '</svg>';
const $ = id => document.getElementById(id);
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
};
// Letter colour for SMALL text: a touch darker so it stays readable (e.g. the gold N).
const tc = L => 'color-mix(in srgb,' + G.letter_colors[L] + ' 78%, black)';
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

let G = null, T = null, letterOf = {}, ALL = [], called = [], sceneIx = 0, tiles = {}, timer = null, armed = null;
const KEY = () => 'bingo-caller:' + G.id + ':' + ALL.length + ':' + G.cards.length;
const save = () => store.set(KEY(), {called, scene: sceneIx});
function rand(n) { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; }

function showScene() {
  const hero = $('hero'), old = hero.querySelector('.scene'); if (old) old.remove();
  if (T.scenes && T.scenes.length) hero.insertAdjacentHTML('afterbegin', T.scenes[sceneIx % T.scenes.length]);
}

// The pictures and header scenes for one game, in that game's art style.
function themeArt(g) {
  const th = DATA.themes[g.theme] || {}, a = (th.art || {})[g.finish || 'color'] || {icons: {}, scenes: {}};
  return {name: th.name, icons: a.icons, scenes: (g.scenes || []).map(n => a.scenes[n]).filter(Boolean)};
}
function load(game) {
  stopAuto();
  G = game; T = themeArt(G);
  const r = document.documentElement.style;
  r.setProperty('--outer', G.colors.frame_outer); r.setProperty('--inner', G.colors.frame_inner);
  r.setProperty('--title', G.colors.title_color); r.setProperty('--subtitle', G.colors.subtitle_color);
  $('t').textContent = G.title; $('st').textContent = G.subtitle;
  $('themeVal').textContent = T.name; $('setVal').textContent = G.label;
  $('cmdEx').textContent = 'python3 generate.py build --theme ' + G.theme + ' --cards 40 --card-seed 7 --save-as my-set';
  $('pathEx').textContent = 'library/' + G.theme + '/generations/my-set/';
  letterOf = {}; G.letters.forEach(L => G.columns[L].forEach(n => letterOf[n] = L));
  ALL = Object.keys(letterOf);
  const saved = store.get(KEY(), {});
  called = (Array.isArray(saved) ? saved : (saved.called || [])).filter(n => letterOf[n]);
  sceneIx = saved.scene || 0;
  showScene();
  tiles = {}; $('board').innerHTML = '';
  G.letters.forEach(L => {
    const col = document.createElement('div'); col.className = 'col'; col.style.setProperty('--c', G.letter_colors[L]);
    col.innerHTML = '<div class="h">' + L + '</div>';
    G.columns[L].forEach(n => {
      const t = document.createElement('div'); t.className = 'tile'; t.style.setProperty('--c', G.letter_colors[L]);
      t.tabIndex = 0; t.setAttribute('role', 'button');
      t.innerHTML = (T.icons[n] || '') + '<span class="n">' + esc(n) + '</span>';
      const toggle = () => { called.includes(n) ? called.splice(called.indexOf(n), 1) : called.push(n); save(); render(false); };
      t.onclick = toggle; t.onkeydown = e => { if (e.key === 'Enter') toggle(); };
      tiles[n] = t; col.appendChild(t);
    });
    $('board').appendChild(col);
  });
  $('cardno').value = ''; $('cardno').max = G.cards.length; $('mini').innerHTML = ''; $('verdict').textContent = '';
  prevWinners = new Set();
  store.set('bingo-caller:last', G.id);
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
  if (f.cards) items.push('<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.cards)) + '">' + ic('printer') + '<span>Bingo cards (PDF)<small>' + G.cards.length + ' cards · ' + sheets + ' sheets</small></span></a>');
  if (f.legend) items.push('<a class="btn" target="_blank" rel="noopener" href="' + esc(fileHref(f.legend)) + '">' + ic('printer') + '<span>Caller sheets (PDF)<small>master sheet + calling cards</small></span></a>');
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
//   * RECOMMENDED voices come first (first one available is the default),
//   * novelty / character / sound-effect voices are hidden,
//   * other English voices and other languages are kept below.
const RECOMMENDED = ['Google US English', 'Samantha', 'Tessa', 'Daniel'];
const HIDDEN = ['Albert', 'Bad News', 'Bahh', 'Bells', 'Boing', 'Bubbles', 'Cellos', 'Deranged', 'Eddy', 'Flo', 'Fred',
  'Good News', 'Grandma', 'Grandpa', 'Hysterical', 'Jester', 'Junior', 'Kathy', 'Organ', 'Pipe Organ', 'Ralph', 'Reed',
  'Rocko', 'Sandy', 'Shelley', 'Superstar', 'Trinoids', 'Whisper', 'Wobble', 'Zarvox'];
const baseName = v => v.name.replace(/\s*\(.*$/, '').trim();          // "Flo (English (US))" -> "Flo"
const recRank = v => { const i = RECOMMENDED.findIndex(r => baseName(v).toLowerCase() === r.toLowerCase()); return i < 0 ? 99 : i; };
const isHidden = v => HIDDEN.some(h => baseName(v).toLowerCase() === h.toLowerCase());
// Saved under a new key so earlier "Browser default" picks give way to the recommended voices
// (speed and pause carry over).
const oldVs = store.get('bingo-caller:voice', {});
const vs = Object.assign({rate: oldVs.rate || 0.9, gap: oldVs.gap || 0.5}, store.get('bingo-caller:voice2', {}));   // vs.voice unset = best recommended
let voices = [];
function fillVoices() {
  if (!('speechSynthesis' in window)) { $('voiceBtn').hidden = true; return; }
  voices = speechSynthesis.getVoices().filter(v => !isHidden(v));
  const opt = v => '<option value="' + esc(v.voiceURI) + '">' + esc(baseName(v)) + (v.lang ? ' (' + esc(v.lang) + ')' : '') + '</option>';
  const byName = (a, b) => a.name.localeCompare(b.name);
  const rec = voices.filter(v => recRank(v) < 99).sort((a, b) => recRank(a) - recRank(b));
  const en = voices.filter(v => recRank(v) === 99 && /^en/i.test(v.lang)).sort(byName);
  const other = voices.filter(v => recRank(v) === 99 && !/^en/i.test(v.lang)).sort((a, b) => a.lang.localeCompare(b.lang) || byName(a, b));
  $('voiceSel').innerHTML =
    (rec.length ? '<optgroup label="Recommended (clear)">' + rec.map(opt).join('') + '</optgroup>' : '') +
    (en.length ? '<optgroup label="Other English voices">' + en.map(opt).join('') + '</optgroup>' : '') +
    (other.length ? '<optgroup label="Other languages">' + other.map(opt).join('') + '</optgroup>' : '') +
    '<option value="">Browser default</option>';
  const chosen = voices.find(v => v.voiceURI === vs.voice);
  $('voiceSel').value = chosen ? vs.voice : (vs.voice === undefined && rec.length ? rec[0].voiceURI : '');
}
function currentVoice() { return voices.find(v => v.voiceURI === $('voiceSel').value); }
function saveVoice() { store.set('bingo-caller:voice2', vs); }
$('rate').value = vs.rate; $('rateV').textContent = (+vs.rate).toFixed(2).replace(/0$/, '') + '×';
$('gap').value = vs.gap; $('gapV').textContent = (+vs.gap).toFixed(1) + ' s';
$('rate').oninput = () => { vs.rate = +$('rate').value; $('rateV').textContent = vs.rate.toFixed(2).replace(/0$/, '') + '×'; saveVoice(); };
$('gap').oninput = () => { vs.gap = +$('gap').value; $('gapV').textContent = vs.gap.toFixed(1) + ' s'; saveVoice(); };
$('voiceSel').onchange = () => { vs.voice = $('voiceSel').value; saveVoice(); };
$('voiceBtn').onclick = () => { const open = $('voice').hidden; $('voice').hidden = !open; $('voiceBtn').setAttribute('aria-expanded', open); };
$('voiceTest').onclick = () => { const was = $('speak').checked; $('speak').checked = true; say('B', 'Bells'); $('speak').checked = was; };
if ('speechSynthesis' in window) { fillVoices(); speechSynthesis.onvoiceschanged = fillVoices; } else { $('voiceBtn').hidden = true; }

function say(L, name) {
  if (!$('speak').checked || !('speechSynthesis' in window)) return;
  try {
    speechSynthesis.cancel();
    const a = new SpeechSynthesisUtterance(SPOKEN[L] || L.toLowerCase()),
          b = new SpeechSynthesisUtterance(name.replace(/&/g, ' and ').toLowerCase());
    const v = currentVoice();
    if (v) { a.voice = b.voice = v; a.lang = b.lang = v.lang; }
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
  ALL.forEach(n => { tiles[n].classList.toggle('on', called.includes(n)); tiles[n].classList.toggle('last', n === last); });
  $('count').textContent = $('heroCount').textContent = called.length + ' of ' + ALL.length + ' called';
  if (last) {
    const L = letterOf[last];
    $('bigwrap').innerHTML = (T.icons[last] || '').replace('class="ico"', 'class="big pop"');
    $('call').innerHTML = '<b style="color:' + G.letter_colors[L] + '">' + L + '</b>' + esc(last);
    $('hint').textContent = called.length === ALL.length ? 'Every picture has been called!' : '';
    if (announce) {
      say(L, last);
      $('live').textContent = L + ', ' + last + '. ' + called.length + ' of ' + ALL.length + ' called.';
      snack('Called <b style="color:#ffd77a">' + L + '</b> ' + esc(last));
    }
  } else {
    $('bigwrap').innerHTML = '';
    $('call').innerHTML = 'Press <b style="font-size:26px;color:var(--inner)">Call next</b> to start';
    $('hint').textContent = 'The spacebar also calls the next picture';
  }
  $('history').innerHTML = called.map(n => '<span>' + (T.icons[n] || '') + '<b style="color:' + tc(letterOf[n]) + '">' + letterOf[n] + '</b> ' + esc(n) + '</span>').reverse().join('');
  document.title = last ? letterOf[last] + ' · ' + last + ' — ' + G.title + ' ' + G.subtitle : G.title + ' ' + G.subtitle + ' — Caller';
  ALL.forEach(n => tiles[n].setAttribute('aria-pressed', called.includes(n)));
  $('mNext').disabled = called.length === ALL.length; $('mUndo').disabled = $('sUndo').disabled = $('nUndo').disabled = !called.length;
  $('next').disabled = called.length === ALL.length; $('undo').disabled = !called.length;
  if ($('cardno').value) check();
  renderCardGrid(announce);
  renderStage();
}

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
function drawCountdown() {
  const on = $('auto').checked;
  ['cd', 'sCd'].forEach(id => {
    const el = $(id); el.hidden = !on; if (!on) return;
    el.classList.toggle('paused', paused);
    const left = nextAt ? Math.max(0, nextAt - Date.now()) : 0;
    el.querySelector('.fill').style.width = paused ? '100%' : (100 - left / period * 100) + '%';
    el.querySelector('.cdText').textContent = paused ? 'Auto-call paused' : 'Next call in ' + Math.ceil(left / 1000) + 's';
  });
  $('sPause').hidden = !on; $('pause').disabled = $('mPause').disabled = !on;
  if (on && !paused && nextAt) requestAnimationFrame(drawCountdown);
}
function setPaused(p) {
  paused = p;
  ['pause', 'sPause', 'mPause'].forEach(id => { $(id).classList.toggle('on', p); $(id).setAttribute('aria-pressed', p); $(id).innerHTML = ic(p ? 'play' : 'pause');
    $(id).setAttribute('aria-label', p ? 'Resume auto-call' : 'Pause auto-call'); });
  runTimer();
}
// Keep the screen awake while presenting or auto-calling: browsers pause a page once the
// screen goes dark, so calls can't continue with the screen off.
let wakeLock = null;
async function updateWakeLock() {
  const want = !$('stage').hidden || ($('auto').checked && !paused);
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
  if (document.visibilityState === 'visible') { updateWakeLock(); if ($('auto').checked && !paused && nextAt && Date.now() >= nextAt) runTimer(); }
});
function stopAuto() { $('auto').checked = false; runTimer(); }
$('sPause').onclick = $('mPause').onclick = () => setPaused(!paused);
$('auto').onchange = () => { if ($('auto').checked && !paused) next(); runTimer(); };
$('pause').onclick = () => setPaused(!paused);
$('secs').oninput = () => { $('secsv').textContent = $('secs').value + 's'; runTimer(); };
$('next').onclick = $('mNext').onclick = next;
function undo() { if (!called.length) return; called.pop(); save(); render(false); hideSnack(); }
$('undo').onclick = $('mUndo').onclick = $('sUndo').onclick = $('nUndo').onclick = undo;
// 2. "Called B Bells" note for a few seconds after each call (Undo is a button next to Pause)
let snackTimer = null;
function snack(html) { $('snackText').innerHTML = html; $('snack').classList.add('show'); clearTimeout(snackTimer); snackTimer = setTimeout(hideSnack, 4500); }
function hideSnack() { $('snack').classList.remove('show'); }
$('reset').onclick = () => {      // two taps: pop-up confirm dialogs are blocked in some viewers
  // Both labels sit in the same spot (the wider one sets the width), so the button never moves.
  const arm = on => { $('reset').classList.toggle('armed', on); $('reset').setAttribute('aria-label', on ? 'Clear boards? Tap again to confirm' : 'New game'); };
  if (!armed) { arm(true); armed = setTimeout(() => { armed = null; arm(false); }, 3000); return; }
  clearTimeout(armed); armed = null; arm(false);
  stopAuto(); called = []; prevWinners = new Set(); $('toast').classList.remove('show');
  sceneIx = (sceneIx + 1) % Math.max(1, T.scenes.length); save(); showScene();
  $('mini').innerHTML = ''; $('verdict').textContent = ''; $('cardno').value = ''; render(false);
};
// 3. Keyboard shortcuts (ignored while typing in a field or with Ctrl/Cmd/Alt held).
function setHelp(open) { $('help').hidden = !open; if (open) $('helpX').focus(); }
$('helpBtn').onclick = $('sHelp').onclick = () => setHelp(true);
$('helpX').onclick = () => setHelp(false);
$('help').onclick = e => { if (e.target === $('help')) setHelp(false); };
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const tag = e.target.tagName;
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(tag)) return;
  const k = e.key;
  if (k === 'Escape') { if (!$('help').hidden) { setHelp(false); e.preventDefault(); } return; }
  if (!$('help').hidden && k !== '?') return;
  if ((k === ' ' && tag !== 'BUTTON') || k === 'n' || k === 'N') { e.preventDefault(); next(); }
  else if (k === 'u' || k === 'U') { e.preventDefault(); undo(); }
  else if (k === 'p' || k === 'P') { if ($('auto').checked) { e.preventDefault(); setPaused(!paused); } }
  else if (k === 'i' || k === 'I') { e.preventDefault(); setInfo($('info').hidden); }
  else if (k === '?') { e.preventDefault(); setHelp($('help').hidden); }
});

// Presenter mode: a full-screen view for a TV or projector (F toggles, Esc exits).
function renderStage() {
  if ($('stage').hidden) return;
  const last = called[called.length - 1];
  $('sT').textContent = G.title; $('sSt').textContent = G.subtitle;
  if (last) {
    const L = letterOf[last];
    $('sNow').innerHTML = (T.icons[last] || '').replace('class="ico"', 'class="pop"') +
      '<div class="s-call"><b style="color:' + G.letter_colors[L] + '">' + L + '</b>' + esc(last) + '</div>';
  } else {
    $('sNow').innerHTML = '<div class="s-wait">Get ready…</div>';
  }
  $('sPrev').innerHTML = called.slice(-5, -1).reverse().map(n => '<div class="s-prev">' + (T.icons[n] || '') +
    '<span><b style="color:' + tc(letterOf[n]) + '">' + letterOf[n] + '</b> ' + esc(n) + '</span></div>').join('');
  $('sNext').disabled = called.length === ALL.length;
  renderStageStatus();
}
// Side panel tabs (choices remembered):
//   All cards - every card number; bingos in red with a star. Sized to fit, no scrollbar.
//   Winners   - each card's first bingo, in order, ties flagged.
//   Called    - a mini master board, called pictures checked off. Sized to fit.
//   Eye       - show / hide the panel.
let sView = store.get('bingo-caller:stageView', 'cards');
let sShow = store.get('bingo-caller:stageShow', true);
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
  $('sCount').innerHTML = $('sCountTop').innerHTML = called.length + ' of ' + ALL.length + ' called' +
    (anyCond && $('sShowCount').checked ? ' · <span class="bingos">' + (n ? n + (n === 1 ? ' card has' : ' cards have') + ' bingo' : 'no bingos yet') + '</span>' : '');
  [['sViewCards', 'cards'], ['sViewWins', 'wins'], ['sViewBoard', 'board']].forEach(([id, v]) => $(id).setAttribute('aria-pressed', sShow && sView === v));
  $('sEye').setAttribute('aria-pressed', sShow); $('sEye').innerHTML = ic(sShow ? 'eye' : 'eye-off');
  $('sEye').setAttribute('aria-label', sShow ? 'Hide this panel' : 'Show this panel');
  const box = $('sStatus');
  $('stage').classList.toggle('status-on', sShow);
  $('stage').classList.toggle('view-board', sShow && sView === 'board');
  if (!(sShow && sView === 'board')) $('stage').classList.remove('wide-board');
  box.hidden = !sShow; if (!sShow) return;
  box.classList.toggle('scroll', sView === 'wins');
  const W = box.clientWidth, H = box.clientHeight, gap = 5;
  if (sView === 'cards') {
    const f = fitCells(G.cards.length, W, H, gap);
    if (f.size < 22) { f.size = 22; f.cols = Math.max(1, Math.floor((W + gap) / (22 + gap))); box.classList.add('scroll'); }   // tiny screens: readable + scroll
    box.innerHTML = '<div class="s-cg" style="grid-template-columns:repeat(' + f.cols + ',' + f.size + 'px)">' +
      G.cards.map((card, i) => {
        const win = anyCond && evalCard(card, cs).met.length > 0;
        return '<div role="button" tabindex="0" data-no="' + (i + 1) + '" aria-label="Card ' + (i + 1) + '" class="' + (win ? 'win' : '') + '" style="height:' + f.size + 'px;font-size:' + Math.max(11, Math.round(f.size * 0.36)) + 'px">' + (i + 1) + '</div>';
      }).join('') + '</div>' + (anyCond ? '' : '<p class="s-note">No win condition ticked</p>');
  } else if (sView === 'board') {
    // Letters across the top (like the master sheet), or down the side when that gives bigger
    // pictures - e.g. a phone on its side, where height is scarce.
    const k = Math.max(...G.letters.map(L => G.columns[L].length)), g2 = 4, half = Math.ceil(k / 2), split = 14;
    // Three layouts; whichever gives the biggest pictures wins:
    //   across - B I N G O over the columns (like the master sheet)
    //   down   - letters down the left side (short, wide screens)
    //   halves - two "across" boards side by side, rows split between them (many pictures per letter)
    const across = Math.floor(Math.min((W - 4 * g2) / 5, (H - k * g2) / (k + 0.7), 72));
    const down = Math.floor(Math.min((W - k * g2) / (k + 0.7), (H - 4 * g2) / 5, 72));
    const halves = k >= 8 ? Math.floor(Math.min((W - 8 * g2 - split) / 10, (H - half * g2) / (half + 0.7), 72)) : 0;
    let size = Math.max(across, down, halves);
    const mode = size === halves ? 'halves' : size === across ? 'across' : 'down';
    // Small pictures on a landscape screen: give the board half the width and draw again at
    // the new size. Window resizes start the choice over.
    if (size < 34 && !$('stage').classList.contains('wide-board') && matchMedia('(orientation:landscape)').matches) { $('stage').classList.add('wide-board'); return renderStageStatus(); }
    if (size < 16) { size = 16; box.classList.add('scroll'); }   // tiny screens: readable + scroll
    const head = Math.round(size * 0.7);
    const tile = (L, r) => { const name = G.columns[L][r];
      return name ? '<div class="t' + (cs.has(name) ? ' on' : '') + '" style="--c:' + G.letter_colors[L] + ';height:' + size + 'px" title="' + esc(L + ' ' + name) + '" data-l="' + L + '" data-name="' + esc(name) + '">' + (T.icons[name] || '') + '</div>' : '<div style="height:' + size + 'px"></div>'; };
    const hdr = L => '<div class="h" style="background:' + G.letter_colors[L] + ';font-size:' + Math.round(head * 0.72) + 'px' + (mode === 'down' ? ';height:' + size + 'px' : '') + '">' + L + '</div>';
    const acrossBoard = (r0, r1) => {
      let h = '<div class="s-mb" style="grid-template-columns:repeat(5,' + size + 'px);grid-template-rows:' + head + 'px">' + G.letters.map(hdr).join('');
      for (let r = r0; r < r1; r++) G.letters.forEach(L => { h += tile(L, r); });
      return h + '</div>';
    };
    let html;
    if (mode === 'down') {
      html = '<div class="s-mb" style="grid-template-columns:' + head + 'px repeat(' + k + ',' + size + 'px)">';
      G.letters.forEach(L => { html += hdr(L); for (let r = 0; r < k; r++) html += tile(L, r); });
      html += '</div>';
    } else if (mode === 'halves') {
      html = '<div class="s-mb2" style="gap:' + split + 'px">' + acrossBoard(0, half) + acrossBoard(half, k) + '</div>';
    } else html = acrossBoard(0, k);
    box.innerHTML = html;
  } else {
    const log = anyCond ? winLog() : [], per = {};
    log.forEach(w => per[w.call] = (per[w.call] || 0) + 1);
    box.innerHTML = log.length
      ? '<ol class="s-wl">' + log.map(w => '<li data-no="' + w.no + '" role="button" tabindex="0"><span class="callno">Call #' + w.call + '</span><span class="card">Card ' + w.no + '</span><span>' +
          esc(w.met.join(' + ')) + '</span>' + (per[w.call] > 1 ? '<span class="tie">tie</span>' : '') + '</li>').join('') + '</ol>'
      : '<p class="s-note">' + (anyCond ? 'No winners yet' : 'No win condition ticked') + '</p>';
  }
}
// Presenter: tap a card number (All cards) or a winner to pop up that card's bingo map.
var sCardNo = 0;
function showStageCard(no, keepFocus) {
  sCardNo = no; const v = cardView(no);
  $('sCardT').textContent = 'Card #' + no; $('sCardMini').innerHTML = v.mini;
  $('sCardV').innerHTML = v.verdict; $('sCardV').style.color = v.color; $('sCard').hidden = false; if (!keepFocus) $('sCardX').focus();
}
function hideStageCard() { sCardNo = 0; $('sCard').hidden = true; }
$('sStatus').addEventListener('click', e => {
  const t = e.target.closest('[data-no]'); if (t) { showStageCard(+t.dataset.no); return; }
  const p = e.target.closest('.t[data-name]'); if (p) showTip(p);
});
// Called board: tap a picture to see its letter and name for a moment.
let tipTimer = null;
function showTip(el) {
  const r = el.getBoundingClientRect(), tip = $('sTip');
  tip.innerHTML = '<b style="color:color-mix(in srgb,' + G.letter_colors[el.dataset.l] + ' 55%, white)">' + el.dataset.l + '</b>' + esc(el.dataset.name);
  tip.hidden = false;
  const half = tip.offsetWidth / 2 + 6, x = Math.min(Math.max(r.left + r.width / 2, half), innerWidth - half);
  tip.style.left = x + 'px'; tip.style.top = Math.max(r.top, tip.offsetHeight + 12) + 'px';
  clearTimeout(tipTimer); tipTimer = setTimeout(() => { tip.hidden = true; }, 2200);
}
window.addEventListener('resize', () => { $('sTip').hidden = true; if ($('stage').classList.contains('wide-board')) { $('stage').classList.remove('wide-board'); renderStageStatus(); } });
$('sStatus').addEventListener('keydown', e => { const t = e.target.closest('[data-no]'); if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); showStageCard(+t.dataset.no); } });
$('sCardX').onclick = hideStageCard;
$('sCard').onclick = e => { if (e.target === $('sCard')) hideStageCard(); };   // tap outside the card
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('sCard').hidden) { e.stopImmediatePropagation(); e.preventDefault(); hideStageCard(); } }, true);
const pickView = v => { sView = v; sShow = true; store.set('bingo-caller:stageView', v); store.set('bingo-caller:stageShow', true); renderStageStatus(); };
$('sViewCards').onclick = () => pickView('cards');
$('sViewWins').onclick = () => pickView('wins');
$('sViewBoard').onclick = () => pickView('board');
$('sEye').onclick = () => { sShow = !sShow; store.set('bingo-caller:stageShow', sShow); renderStageStatus(); };
// Re-fit when the window or panel changes size (e.g. the Controls drawer opens).
let fitQueued = false;
if ('ResizeObserver' in window) new ResizeObserver(() => { if (fitQueued) return; fitQueued = true; requestAnimationFrame(() => { fitQueued = false; renderStageStatus(); }); }).observe($('sStatus'));

// Controls drawer: while presenting, the REAL controls are moved into the drawer (and moved
// back on exit), so both views always share one set of settings and listeners.
const moved = [];
function moveIn(el, dest) { if (!el) return; const ph = document.createComment('ph'); el.parentNode.insertBefore(ph, el); dest.appendChild(el); moved.push([el, ph]); }
function moveBack() { while (moved.length) { const [el, ph] = moved.pop(); ph.parentNode.insertBefore(el, ph); ph.remove(); } }
function setDrawer(open) { $('sDrawer').hidden = !open; $('sCtl').setAttribute('aria-expanded', open); }
$('sCtl').onclick = () => setDrawer($('sDrawer').hidden);
$('sDrawerX').onclick = () => { setDrawer(false); $('sCtl').focus(); };
// "· # cards have bingo" on the presenter count line can be turned off (remembered).
$('sShowCount').checked = store.get('bingo-caller:stageShowCount', true);
$('sShowCount').onchange = () => { store.set('bingo-caller:stageShowCount', $('sShowCount').checked); renderStageStatus(); };
function setStage(open) {
  if (!open && typeof hideStageCard === 'function') hideStageCard();
  $('stage').hidden = !open;
  document.body.style.overflow = open ? 'hidden' : '';
  if (open) {
    moveIn($('callBody'), $('dCall')); moveIn($('gameBody'), $('dGame'));
    setDrawer(false);
    document.body.classList.add('presenting');
    renderStage(); drawCountdown();
    requestAnimationFrame(() => { document.body.style.setProperty('--sbar', document.querySelector('.s-bar').offsetHeight + 'px');
                                  document.body.style.setProperty('--stop', ($('sTop').offsetHeight + 6) + 'px'); });
    goFullscreen();
    $('sNext').focus();
  } else {
    moveBack();
    document.body.classList.remove('presenting');

    try { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); } catch (e) {}
    $('stageBtn').focus();
  }
  try { sessionStorage.setItem('bingo-caller:presenting', open ? '1' : ''); } catch (e) {}   // survives a reload
  updateWakeLock();
}
function goFullscreen() { try { const p = $('stage').requestFullscreen && $('stage').requestFullscreen(); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
// Back from a dark screen: full screen was dropped, so the next tap on the presenter restores it.
$('stage').addEventListener('pointerdown', () => { if (!document.fullscreenElement && document.fullscreenEnabled) goFullscreen(); });
$('stageBtn').onclick = () => setStage(true);
$('sExit').onclick = () => setStage(false);
$('sNext').onclick = next;
// Leaving full screen (e.g. Esc) closes presenter mode - but not when the screen just went
// dark or the app was switched away, which also drops full screen on phones.
document.addEventListener('fullscreenchange', () => {
  if (document.fullscreenElement || $('stage').hidden) return;
  if (document.visibilityState !== 'visible' || Date.now() - lastVisChange < 2000) return;
  setStage(false);
});
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey || !$('help').hidden) return;
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
  if (e.key === 'f' || e.key === 'F') { e.preventDefault(); setStage($('stage').hidden); }
  else if (e.key === 'Escape' && !$('stage').hidden) setStage(false);
});

// Game setup panel: which set is loaded, printing and info (kept off the calling screen)
function setInfo(open, quiet) { $('info').hidden = !open; $('infoBtn').setAttribute('aria-expanded', open); if (open && !quiet) $('info').scrollIntoView({block: 'nearest'}); }
$('infoBtn').onclick = () => setInfo($('info').hidden);
$('infoClose').onclick = $('infoX').onclick = () => { setInfo(false); $('infoBtn').focus(); };
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('info').hidden) setInfo(false); });

// card checker. Win conditions (any combination):
//   Line         - any of the 12 lines: 5 rows, 5 columns, 2 diagonals
//   Four Corners - squares 0, 4, 20, 24
//   Cover All    - all 25 squares
// FREE (null) always counts as marked.
const LINES = [];
for (let i = 0; i < 5; i++) { LINES.push([0,1,2,3,4].map(c => i * 5 + c)); LINES.push([0,1,2,3,4].map(r => r * 5 + i)); }
LINES.push([0,6,12,18,24]); LINES.push([4,8,12,16,20]);
const CORNERS = [0, 4, 20, 24], ALL25 = [...Array(25).keys()];
const WIN_IDS = ['winLine', 'winCorners', 'winAll'];
const savedWins = store.get('bingo-caller:wins', {winLine: true});
WIN_IDS.forEach(id => { $(id).checked = !!savedWins[id]; $(id).onchange = () => { store.set('bingo-caller:wins', Object.fromEntries(WIN_IDS.map(k => [k, $(k).checked]))); $('cardno').value ? check() : renderCardGrid(false); }; });
// Does a card win under the ticked conditions? Returns what it met and which squares.
function evalCard(card, calledSet) {
  const cs = calledSet || new Set(called);
  const hit = card.map(n => n === null || cs.has(n));
  const full = cells => cells.every(i => hit[i]);
  const met = [], winCells = new Set();
  if ($('winLine').checked) {
    const lines = LINES.filter(full);
    if (lines.length) { met.push(lines.length > 1 ? lines.length + ' lines' : 'a line'); lines.flat().forEach(i => winCells.add(i)); }
  }
  if ($('winCorners').checked && full(CORNERS)) { met.push('Four Corners'); CORNERS.forEach(i => winCells.add(i)); }
  if ($('winAll').checked && full(ALL25)) { met.push('Cover All'); ALL25.forEach(i => winCells.add(i)); }
  return {hit, met, winCells};
}

// The grid of every card number: winners light up after each call; click one to check it.
let prevWinners = new Set();
function renderCardGrid(flashNew) {
  if (!G) return;
  const sel = parseInt($('cardno').value, 10), winners = new Set(), cs = new Set(called);
  $('cardgrid').innerHTML = G.cards.map((card, i) => {
    const no = i + 1, win = evalCard(card, cs).met.length > 0;
    if (win) winners.add(no);
    const cls = (win ? 'win' : '') + (no === sel ? ' sel' : '') + (win && flashNew && !prevWinners.has(no) ? ' new' : '');
    return '<button type="button" class="' + cls + '" data-no="' + no + '" aria-label="Card ' + no + (win ? ', has bingo' : '') + '">' + no + '</button>';
  }).join('');
  const fresh = [...winners].filter(no => !prevWinners.has(no));
  prevWinners = winners;
  renderWinLog();
  if (flashNew && fresh.length) announceWinners(fresh);
  renderStageStatus();
  const n = winners.size;
  $('cgCount').innerHTML = !WIN_IDS.some(id => $(id).checked) ? '' : n ? n + (n === 1 ? ' card has' : ' cards have') + ' bingo <span class="star"></span>' : 'no bingos yet';
}
// Winners log: for each card, the call number on which it FIRST won (under the ticked
// conditions). Worked out from the call order, so it stays right after undo or changes.
function winLog() {
  const at = {}; called.forEach((n, i) => at[n] = i + 1);          // picture -> call number
  const pats = [];
  if ($('winLine').checked) LINES.forEach(l => pats.push(['Line', l]));
  if ($('winCorners').checked) pats.push(['Four Corners', CORNERS]);
  if ($('winAll').checked) pats.push(['Cover All', ALL25]);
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
function renderWinLog() {
  const log = winLog(), perCall = {};
  log.forEach(w => perCall[w.call] = (perCall[w.call] || 0) + 1);
  $('winWrap').hidden = !log.length;
  $('winCount').textContent = log.length ? log.length + (log.length === 1 ? ' winner' : ' winners') : '';
  $('winlog').innerHTML = log.map(w => '<li data-no="' + w.no + '"><span class="callno">Call #' + w.call + '</span>' +
    '<span class="card">Card ' + w.no + '</span><span>' + esc(w.met.join(' + ')) + '</span>' +
    (perCall[w.call] > 1 ? '<span class="tie">tie</span>' : '') + '</li>').join('');
}
$('winlog').onclick = e => { const li = e.target.closest('li[data-no]'); if (li) { $('cardno').value = li.dataset.no; check(); } };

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
  toast(ic('trophy') + '<span>' + txt + '</span>');
  chime();
}
$('chime').checked = store.get('bingo-caller:chime', true);
$('chime').onchange = () => store.set('bingo-caller:chime', $('chime').checked);

// Collapsible sections: the triangle hides/shows a section; state remembered.
const SECTIONS = {call: () => [$('callBody')], game: () => [$('gameBody')], history: () => [$('history')], cards: () => [$('cardgrid')], winners: () => [$('winlog')], check: () => [$('checkBody')], board: () => [$('board')]};
const collapsed = store.get('bingo-caller:collapsed', {});
function applySection(key) {
  const shut = !!collapsed[key];
  document.querySelectorAll('.tog[data-sec="' + key + '"]').forEach(b => b.setAttribute('aria-expanded', !shut));
  SECTIONS[key]().forEach(el => { el.hidden = shut; });
}
document.querySelectorAll('.tog[data-sec]').forEach(b => b.onclick = () => {
  const k = b.dataset.sec;
  collapsed[k] = !collapsed[k]; store.set('bingo-caller:collapsed', collapsed); applySection(k);
});
Object.keys(SECTIONS).forEach(applySection);

$('cardgrid').onclick = e => {
  const b = e.target.closest('button[data-no]'); if (!b) return;
  if (b.dataset.no === $('cardno').value && !$('checkOut').hidden) { clearCheck(); return; }
  $('cardno').value = b.dataset.no; check();
};

// One card's bingo map and verdict (used by Check a card and the presenter pop-up).
function cardView(no) {
  const card = G.cards[no - 1];
  if (!card) return {mini: '', verdict: 'Card #' + (no || '?') + " isn't in this set (1–" + G.cards.length + ').', color: ''};
  const {hit, met, winCells} = evalCard(card);
  let html = '<div class="mini">' + G.letters.map(L => '<div class="lh" style="background:' + G.letter_colors[L] + '">' + L + '</div>').join('');
  card.forEach((n, i) => {
    const cls = (winCells.has(i) ? 'win' : hit[i] ? 'hit' : '') + (n === null ? ' free' : '');
    html += '<div class="' + cls + '">' + (n === null ? esc(G.free_top) : (T.icons[n] || '') + esc(n)) + '</div>';
  });
  html += '</div>';
  const marked = hit.filter(Boolean).length;
  if (!WIN_IDS.some(id => $(id).checked)) return {mini: html, verdict: 'Tick at least one win condition in Game settings.', color: ''};
  return {mini: html, color: met.length ? G.colors.frame_outer : '',
          verdict: met.length ? ic('check-circle') + '<span>BINGO! Card #' + no + ' has ' + esc(met.join(' + ')) + '.</span>'
                              : '<span>No bingo yet — ' + marked + ' of 25 squares marked.</span>'};
}
function check() {
  const v = cardView(parseInt($('cardno').value, 10));
  renderCardGrid(false);
  $('checkOut').hidden = false;
  $('mini').innerHTML = v.mini; $('verdict').innerHTML = v.verdict; $('verdict').style.color = v.color;
}
// Close the checked card (the x, or tapping the same card number again).
function clearCheck() { $('cardno').value = ''; $('checkOut').hidden = true; $('mini').innerHTML = $('verdict').innerHTML = ''; renderCardGrid(false); }
$('checkX').onclick = clearCheck;
$('check').onclick = check;
$('cardno').addEventListener('keydown', e => { if (e.key === 'Enter') check(); });

// library picker: Theme -> Saved set, plus loading any game.json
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
  el.innerHTML = html + '.';
  const repo = src.repo || 'https://github.com/bh-automates/BingoGenerator';
  $('skillZip').href = repo + '/raw/main/skill/picture-bingo-generator.zip';
  $('repoZip').href = repo;
}
// Open game file: works on every caller page. A game.json carries its own pictures,
// so sets from any theme (or anyone) can be loaded.
$('openWrap').hidden = false;
$('openBtn').onclick = () => $('file').click();
$('file').onchange = async () => {
  const f = $('file').files[0]; if (!f) return;
  try {
    const g = JSON.parse(await f.text());
    if (!g.columns || !g.cards || !g.letters) throw new Error('not a game.json');
    if (g.assets) {                         // pictures travel inside game.json
      const th = DATA.themes[g.theme] || (DATA.themes[g.theme] = {name: g.assets.name, art: {}});
      const a = th.art[g.finish || 'color'] || (th.art[g.finish || 'color'] = {icons: {}, scenes: {}});
      Object.assign(a.icons, g.assets.icons || {});
      (g.assets.scene_names || []).forEach((n, i) => { if (g.assets.scenes && g.assets.scenes[i] && !a.scenes[n]) a.scenes[n] = g.assets.scenes[i]; });
      g.scenes = g.assets.scene_names || g.scenes || [];
      delete g.assets;
      if (![...$('themeSel').options].some(o => o.value === g.theme))
        $('themeSel').insertAdjacentHTML('beforeend', '<option value="' + esc(g.theme) + '">' + esc(th.name) + '</option>');
    }
    const art = themeArt(g);
    if (!DATA.themes[g.theme] || g.letters.some(L => (g.columns[L] || []).some(n => !art.icons[n]))) {
      $('hint').textContent = 'That file is missing some pictures — rebuild it with the latest generator, or open its own caller.html.'; setInfo(false); return;
    }
    g.id = g.id || (g.theme + '/' + f.name); g.label = (g.label || f.name) + ' (opened)';
    if (!DATA.library) { DATA.library = true; $('fixed').hidden = true; $('pick').hidden = false;
      const slugs = [...new Set(DATA.games.map(x => x.theme).concat(g.theme))];
      $('themeSel').innerHTML = slugs.map(s => '<option value="' + esc(s) + '">' + esc(DATA.themes[s].name) + '</option>').join('');
      $('themeSel').onchange = () => fillSets($('themeSel').value);
      $('setSel').onchange = () => load(DATA.games.find(x => x.id === $('setSel').value)); }
    DATA.games.push(g); $('themeSel').value = g.theme; fillSets(g.theme, g.id); setInfo(false);
  } catch (e) { $('hint').textContent = 'Couldn’t read that file — choose a game.json from a saved set.'; setInfo(false); }
  $('file').value = '';
};


// Installable app: register the offline worker and show "Install app" when the browser offers it.
if (DATA.pwa) {
  $('installWrap').hidden = false;
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost'))
    navigator.serviceWorker.register('sw.js').catch(() => {});
  let deferred = null;
  const showInstall = on => { $('installBtn').hidden = !on; };
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferred = e; showInstall(true); });
  window.addEventListener('appinstalled', () => showInstall(false));
  $('installBtn').onclick = async () => { if (!deferred) return; deferred.prompt(); try { await deferred.userChoice; } catch (e) {} deferred = null; showInstall(false); };
}

if (DATA.library) {
  $('pick').hidden = false;
  const slugs = Object.keys(DATA.themes).filter(s => DATA.games.some(g => g.theme === s));
  $('themeSel').innerHTML = slugs.map(s => '<option value="' + esc(s) + '">' + esc(DATA.themes[s].name) + '</option>').join('');
  $('themeSel').onchange = () => fillSets($('themeSel').value);
  $('setSel').onchange = () => load(DATA.games.find(g => g.id === $('setSel').value));
  const lastId = store.get('bingo-caller:last', null);
  const start = DATA.games.find(g => g.id === lastId) || DATA.games[0];
  $('themeSel').value = start.theme; fillSets(start.theme, start.id);
  if (!lastId) setInfo(true, true);   // first visit: start at Game setup so the right set gets picked
} else {
  $('fixed').hidden = false;
  load(DATA.games[0]);
}
try { if (sessionStorage.getItem('bingo-caller:presenting') === '1') setStage(true); } catch (e) {}
}
</script>
</body></html>
"""
