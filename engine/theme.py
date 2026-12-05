"""Load a theme pack from library/<slug>/.

A theme pack is a folder:
    theme.json   name, text, look (colors), drawing style notes, scenes, presets (icon lists)
    icons.py     defines ICONS = {"Name": "<svg markup on a 100x100 canvas>", ...}
                 and optionally STYLES = {"style": {same names: markup}, ...}: one theme drawn
                 several ways; a preset picks one with "style"
    scenes.py    (optional) defines SCENES = {"name": function_returning_svg_markup, ...}
    generations/ saved runs: each has settings.json (+ the PDFs), so a set can be
                 rebuilt or reprinted without redoing any work
"""
import importlib.util
import json
import os

from .svgkit import wrap_icon, wrap_scene

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(ROOT, "library")

NEUTRAL_LOOK = {
    "frame_outer": "#444444", "frame_inner": "#999999",
    "title_color": "#2B2B2B", "subtitle_color": "#555555", "free_top_color": "#2B2B2B", "free_bottom_color": "#555555",
    "letter_colors": {"B": "#C8102E", "I": "#1E7B3A", "N": "#C98A00", "G": "#2E6DA4", "O": "#7A1F5C"},
    "title_font": "Lora", "free_bottom_font": "Lora",
}


def _load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def list_themes():
    if not os.path.isdir(LIBRARY):
        return []
    return sorted(d for d in os.listdir(LIBRARY) if os.path.isfile(os.path.join(LIBRARY, d, "theme.json")))


class Theme:
    def __init__(self, slug):
        self.slug = slug
        self.dir = os.path.join(LIBRARY, slug)
        cfg_path = os.path.join(self.dir, "theme.json")
        if not os.path.isfile(cfg_path):
            raise SystemExit(f"No theme '{slug}' in library/. Available: {', '.join(list_themes()) or 'none'}")
        with open(cfg_path) as f:
            self.meta = json.load(f)
        mod = _load_module(os.path.join(self.dir, "icons.py"), f"theme_{slug}_icons")
        self.icons = mod.ICONS
        # optional drawing styles: the same picture names drawn differently, picked by a preset's "style"
        self.styles = getattr(mod, "STYLES", {})

        sp = os.path.join(self.dir, "scenes.py")
        self.scenes = _load_module(sp, f"theme_{slug}_scenes").SCENES if os.path.isfile(sp) else {}
        draw = self.meta.get("drawing", {})
        self.outline = draw.get("outline_color", "#2B2B2B")
        self.outline_width = draw.get("outline_width", 2.5)

    # --- presets: a named icon list (priority order) + optional text/scene overrides
    def preset(self, name=None):
        presets = self.meta.get("presets", {})
        name = name or self.meta.get("default_preset") or next(iter(presets), None)
        if name not in presets:
            raise SystemExit(f"Theme '{self.slug}' has no preset '{name}'. Presets: {', '.join(presets)}")
        return name, presets[name]

    def categories(self, preset):
        """A preset's categories per column, or None. In theme.json a preset may set
        "categories": {"B": {"name": "Food", "pictures": [...]}, ...} (the name is optional, so
        {"B": [...]} works too). Each column then holds only its own category's pictures, in
        listed order, instead of the letter-lock / A-Z plan. Returns {L: {"name", "pictures"}}."""
        cats = preset.get("categories")
        if not cats:
            return None
        out = {}
        for L, c in cats.items():
            c = {"pictures": c} if isinstance(c, list) else c
            out[L] = {"name": c.get("name") or "", "pictures": list(c.get("pictures", []))}
        return out

    def use_preset(self, preset):
        """Remember the preset being built, so look() picks up its own colors (a preset may set
        "look": {...} to recolor the frame, title and letters, e.g. one theme drawn once with a
        blue, a pink and a neutral version)."""
        self._preset_look = (preset or {}).get("look", {})

    def look(self):
        own = getattr(self, "_preset_look", {})
        out = {**NEUTRAL_LOOK, **self.meta.get("look", {}), **own}
        if "letter_colors" in own:   # a preset may recolor only some letters
            out["letter_colors"] = {**NEUTRAL_LOOK.get("letter_colors", {}),
                                    **self.meta.get("look", {}).get("letter_colors", {}), **own["letter_colors"]}
        return out

    def style_icons(self, style=None):
        return self.styles[style] if style else self.icons

    def icon_svg(self, name, finish, style=None):
        return wrap_icon(self.style_icons(style)[name], finish, self.outline, self.outline_width)

    def scene_svg(self, name, uid, finish):
        return wrap_scene(self.scenes[name](), uid, finish)
