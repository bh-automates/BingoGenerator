"""`new-theme`: an empty theme pack to draw pictures into."""
import json
import os

from .theme import LIBRARY

TEMPLATE_ICONS = '''"""{name} theme - icon library.

Drawing style: describe it in theme.json "drawing" and keep every icon consistent.
Each icon is inner SVG markup on a 100x100 canvas, drawn back to front. The
engine adds the shared outline (theme.json drawing.outline_*) to every shape;
use stroke="none" for eye dots and highlights.
"""
from engine.svgkit import star_pts  # noqa: F401  (handy for stars, flowers)

# Palette - use only these so the set matches.
RED, GREEN, GOLD, BLUE, WHITE, INK = "#D42A3A", "#2E8B47", "#F2B632", "#3F7FC1", "#FFFFFF", "#2B2B2B"

ICONS = {{}}

ICONS["Example Star"] = f\'\'\'
<polygon points="{{star_pts(50, 54, 40, 17)}}" fill="{{GOLD}}"/>
\'\'\'
'''

TEMPLATE_SCENES = '''"""{name} theme - header scenes (500x188 canvas, pale colors, keep the middle third clear)."""


def scene_plain():
    return ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#EEF3F8"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient></defs>'
            '<rect width="500" height="188" fill="url(#sky)"/>'
            '<path d="M0 160 Q250 140 500 160 L500 188 L0 188 Z" fill="#F4F7FA" stroke="#C9D4DE" stroke-width="1.4"/>')


SCENES = {{"plain": scene_plain}}
'''


def cmd_new_theme(args):
    d = os.path.join(LIBRARY, args.slug)
    if os.path.exists(d):
        raise SystemExit(f"library/{args.slug} already exists")
    os.makedirs(os.path.join(d, "generations"))
    meta = {
        "name": args.name, "description": "",
        "drawing": {"style": "Describe the drawing style here (e.g. flat cartoon clip-art, bold shapes, dark rounded outline).",
                    "canvas": "100x100, drawn back to front", "outline_color": "#2B2B2B", "outline_width": 2.5},
        "text": {"title": args.name, "subtitle": "Picture Bingo", "free_top": "FREE", "free_bottom": ""},
        "look": {}, "scenes": ["plain"], "default_preset": "main",
        "presets": {"main": {"label": "Main set", "icons": ["Example Star"]}},
    }
    with open(os.path.join(d, "theme.json"), "w") as f:
        json.dump(meta, f, indent=2)
    with open(os.path.join(d, "icons.py"), "w") as f:
        f.write(TEMPLATE_ICONS.format(name=args.name))
    with open(os.path.join(d, "scenes.py"), "w") as f:
        f.write(TEMPLATE_SCENES.format(name=args.name))
    open(os.path.join(d, "generations", ".gitkeep"), "w").close()
    print(f"created library/{args.slug}/ - draw icons in icons.py, list them in theme.json presets")
