"""`index`: library/index.json, each picture's .svg, every saved set's built files, and the
library caller (index.html) with its app files."""
import json
import os
import re

from .app_files import write_app_files
from .build_set import game_from_settings
from .built_files import put
from .caller import caller_html
from .planner import LETTERS
from .skill_zip import build_skill_zip
from .theme import ROOT, Theme, list_themes, LIBRARY
from .version import repo_source


def _slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def pick_featured(spec, games):
    """'theme' or 'theme/preset' -> the id of that theme's (preset's) biggest saved set, or None."""
    slug, _, preset = (spec or "").partition("/")
    cand = [g for g in games if g["theme"] == slug and (not preset or g.get("preset") == preset)]
    if not cand:
        return None
    return max(cand, key=lambda g: (sum(len(g["columns"][L]) for L in g["letters"]), len(g["cards"])))["id"]


def resolve_featured(library_games):
    """library/featured.json -> {"by_month": {"1": set id, ...}, "otherwise": set id} for the library page."""
    path = os.path.join(LIBRARY, "featured.json")
    if not os.path.isfile(path):
        return {}
    with open(path) as f:
        spec = json.load(f)
    games = [g for _, gs in library_games for g in gs]
    out = {"by_month": {}, "otherwise": pick_featured(spec.get("otherwise"), games)}
    for m, v in (spec.get("by_month") or {}).items():
        gid = pick_featured(v, games)
        if gid and str(m).isdigit() and 1 <= int(m) <= 12:   # tests/check_library.py reports anything else
            out["by_month"][str(int(m))] = gid
    return out


def write_index():
    """library/index.json: every theme, its words (with letter + svg path), presets and saved sets.
    Also writes each picture as library/<theme>/svg/<word>.svg so other apps can use them."""
    index = {"themes": []}
    library_games = []
    for slug in list_themes():
        t = Theme(slug)
        sdir = os.path.join(t.dir, "svg")
        words = []
        for name in sorted(t.icons, key=str.lower):
            fn = _slug(name) + ".svg"
            put(os.path.join(sdir, fn), t.icon_svg(name, "color").replace('class="ico" ', ""))
            pinned = next((L for p in t.meta.get("presets", {}).values() for L, c in (t.categories(p) or {}).items()
                           if name in c["pictures"]), None)
            words.append({"word": name, "letter_if_fixed": pinned or (name[0].upper() if name[0].upper() in LETTERS else None),
                          "svg": f"library/{slug}/svg/{fn}"})
        gens, games = [], []
        gdir = os.path.join(t.dir, "generations")
        for g in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
            sp = os.path.join(gdir, g, "settings.json")
            if os.path.isfile(sp):
                _, gd = game_from_settings(sp)
                games.append(gd)
                with open(sp) as f:
                    st = json.load(f)
                gens.append({"name": g, "preset": st.get("preset"), "style": st.get("style"), "cards": st.get("cards"),
                             "per_letter": st.get("per_letter"), "columns": st.get("columns"),
                             "caller": f"library/{slug}/generations/{g}/caller.html",
                             "pdfs": [f"library/{slug}/generations/{g}/cards.pdf",
                                      f"library/{slug}/generations/{g}/caller_legend.pdf"]})
        index["themes"].append({
            "slug": slug, "name": t.meta.get("name", slug), "description": t.meta.get("description", ""),
            "drawing_style": t.meta.get("drawing", {}).get("style", ""),
            "scenes": list(t.scenes), "words": words,
            "presets": {k: v.get("icons") or [n for c in t.categories(v).values() for n in c["pictures"]]
                        for k, v in t.meta.get("presets", {}).items()},
            "styles": list(t.styles),
            "categories": {k: t.categories(v) for k, v in t.meta.get("presets", {}).items() if t.categories(v)},
            "generations": gens,
        })
        if games:
            library_games.append((t, games))
    put(os.path.join(LIBRARY, "index.json"), json.dumps(index, indent=1))
    print("index  -> library/index.json")
    build_skill_zip()
    if library_games:   # the library caller: every saved set, with a Theme -> Version picker
        html = put(os.path.join(ROOT, "index.html"),
                   caller_html(library_games, library=True, source=repo_source(), pwa=True,
                               featured=resolve_featured(library_games)), dated=True)
        print("library caller -> index.html")
        write_app_files(html)
