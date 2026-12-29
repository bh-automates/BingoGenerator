#!/usr/bin/env python3
"""Picture Bingo Generator.

Commands
  list                               themes, presets, scenes, icons, saved generations
  build  --theme T [options]         make cards + caller legend (output/ by default)
  build  --config SETTINGS.json      rebuild from saved settings (e.g. a generation)
  build  ... --save-as NAME          also save this run in library/T/generations/NAME/
  build  ... --sample                one sheet of cards + the legend, for approval
  export --theme T [--generation G]  stand-alone zip of the engine + one theme (+ PDFs)
  new-theme SLUG --name "Easter"     start an empty theme pack to draw icons into
  caller --config SETTINGS.json      (re)make the caller app for a saved set
  index                              rebuild library/index.json, per-picture SVGs, every
                                     set's caller.html, and index.html (the library caller)
  status                             do those built files still match the source? Writes nothing

Every build also writes game.json (columns + every card) and caller.html,
a self-contained calling app for that set. A saved set also gets cards.json:
its cards exactly as printed, the record every later rebuild is held to.

Settings are merged lowest -> highest: DEFAULTS, theme.json, the preset,
a --config file, then command-line flags. Run `build --help` for every option.
"""
import argparse
import io
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine.theme import Theme, list_themes, LIBRARY          # noqa: E402
from engine.svgkit import FINISHES                             # noqa: E402
from engine import built_files                                 # noqa: E402
from engine.built_files import WOULD_CHANGE                    # noqa: E402
from engine.build_set import DEFAULTS, BOOL_KEYS, settings_cfg, build, game_from_settings   # noqa: E402
from engine.library_index import write_index                   # noqa: E402


# ------------------------------------------------------------------ commands
def cmd_list(_args):
    for slug in list_themes():
        t = Theme(slug)
        print(f"\n{slug}: {t.meta.get('name', slug)} - {len(t.icons)} icons, scenes: {', '.join(t.scenes) or 'none'}")
        if t.styles:
            print(f"   drawing styles: {', '.join(t.styles)}")

        for name, p in t.meta.get("presets", {}).items():
            cats = t.categories(p)
            n = len(p["icons"]) if p.get("icons") else sum(len(c["pictures"]) for c in (cats or {}).values())
            print(f"   preset {name}: {p.get('label', '')} ({n} icons)")
            if cats:
                print("      categories per column: " + ", ".join(
                    f"{L} {c['name'] or (c['pictures'][0] + '-' + c['pictures'][-1])}" for L, c in cats.items()))
        gdir = os.path.join(t.dir, "generations")
        if os.path.isdir(gdir):
            for g in sorted(os.listdir(gdir)):
                print(f"   generation {g}")
        print(f"   icons: {', '.join(sorted(t.icons))}")


def cmd_build(args):
    cfg = dict(DEFAULTS)
    if args.config:
        with open(args.config) as f:
            cfg = settings_cfg(json.load(f))
    for k in DEFAULTS:
        v = getattr(args, k, None)
        if v is not None:
            cfg[k] = v
    if not cfg["theme"]:
        raise SystemExit("Pick a theme with --theme (see `generate.py list`) or give --config")
    build(cfg, sample=args.sample, save_as=args.save_as, out=args.out, html_only=args.html_only, force=args.force)


def cmd_caller(args):
    game_from_settings(args.config)
    print("caller ->", os.path.join(os.path.dirname(os.path.abspath(args.config)), "caller.html"))


def cmd_index(_args):
    write_index()


def cmd_status(_args):
    """Do the built files in the repo (index.html, every caller.html, sw.js, library/index.json ...)
    still match the source? Runs the same build as `index` without writing anything. On main this
    should say ok; on a branch the built files are expected to lag (GitHub rebuilds them after a merge)."""
    built_files.DRY = True
    del WOULD_CHANGE[:]
    out = sys.stdout
    sys.stdout = io.StringIO()      # the build's own progress lines aren't the answer
    try:
        write_index()
    finally:
        sys.stdout = out
        built_files.DRY = False
    if WOULD_CHANGE:
        print(f"status FAIL: {len(WOULD_CHANGE)} built file(s) no longer match the source "
              "(run `python3 generate.py index`, or merge to main and let GitHub rebuild):")
        for p in WOULD_CHANGE[:40]:
            print("  " + p)
        if len(WOULD_CHANGE) > 40:
            print(f"  ... and {len(WOULD_CHANGE) - 40} more")
        sys.exit(1)
    print("status ok: the built files match the source")


def cmd_export(args):
    theme = Theme(args.theme)
    name = f"{args.theme}-{args.generation}" if args.generation else args.theme
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    path = os.path.join(ROOT, "dist", f"bingo-{name}.zip")
    top = f"bingo-{name}"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        def add(src, arc):
            z.write(src, os.path.join(top, arc))
        add(os.path.join(ROOT, "generate.py"), "generate.py")
        for f in sorted(os.listdir(os.path.join(ROOT, "engine"))):
            if f.endswith((".py", ".js")):      # qr.js: the caller page is built with it
                add(os.path.join(ROOT, "engine", f), f"engine/{f}")
        # fonts/: the sheets carry these fonts. src/: the caller page's styles, markup and script.
        for folder in ("fonts", "src"):
            for base, dirs, names in os.walk(os.path.join(ROOT, folder)):
                dirs.sort()
                for f in sorted(n for n in names if not n.startswith(".") and not n.endswith("~")):
                    add(os.path.join(base, f), os.path.relpath(os.path.join(base, f), ROOT))
        for f in ("theme.json", "icons.py", "scenes.py"):
            if os.path.isfile(os.path.join(theme.dir, f)):
                add(os.path.join(theme.dir, f), f"library/{args.theme}/{f}")
        gens = [args.generation] if args.generation else (
            sorted(os.listdir(os.path.join(theme.dir, "generations"))) if os.path.isdir(os.path.join(theme.dir, "generations")) else [])
        for g in gens:
            gd = os.path.join(theme.dir, "generations", g)
            if not os.path.isdir(gd):
                raise SystemExit(f"No generation '{g}' in {theme.slug}")
            for f in sorted(os.listdir(gd)):
                add(os.path.join(gd, f), f"library/{args.theme}/generations/{g}/{f}")
        first = gens[0] if gens else None
        run = f"""# {theme.meta.get('name', args.theme)} Picture Bingo

## Just want to play?
{"Open `library/%s/generations/%s/` and print `cards.pdf` (landscape, Actual size) and `caller_legend.pdf`." % (args.theme, first) if first else "Build the cards first (below)."}

## Make new cards (no Claude needed)
Needs Python 3.9+ and Google Chrome.

    python3 generate.py list
    python3 generate.py build --theme {args.theme} --cards 40 --card-seed 7
{"    python3 generate.py build --config library/%s/generations/%s/settings.json   # rebuild this exact set" % (args.theme, first) if first else ""}

New PDFs appear in `output/{args.theme}/`. Run `python3 generate.py build --help` for every option
(portrait/landscape, finish, pictures per letter, header on/off, and more).
"""
        z.writestr(os.path.join(top, "RUN_ME.md"), run)
    print("exported ->", path)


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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="themes, presets, scenes, icons, generations").set_defaults(fn=cmd_list)

    b = sub.add_parser("build", help="make cards + legend")
    b.add_argument("--config", help="settings JSON (e.g. library/<theme>/generations/<name>/settings.json)")
    b.add_argument("--theme"); b.add_argument("--preset")
    b.add_argument("--style", help="drawing style, for themes drawn several ways (default: the preset's)")
    b.add_argument("--orientation", choices=["landscape", "portrait"])
    b.add_argument("--finish", choices=FINISHES)
    b.add_argument("--per-letter", dest="per_letter", type=int)
    b.add_argument("--cards", type=int)
    for k in BOOL_KEYS:
        b.add_argument("--" + k.replace("_", "-"), dest=k, action=argparse.BooleanOptionalAction, default=None)
    for k in ("title", "subtitle", "free_top", "free_bottom"):
        b.add_argument("--" + k.replace("_", "-"), dest=k)
    b.add_argument("--card-seed", dest="card_seed", type=int)
    b.add_argument("--column-seed", dest="column_seed", type=int)
    b.add_argument("--save-as", dest="save_as", help="save to library/<theme>/generations/NAME/ (a new name; see --force)")
    b.add_argument("--force", action="store_true", help="with --save-as: replace a saved set that already exists")
    b.add_argument("--out", help="output folder (default output/<theme>/)")
    b.add_argument("--sample", action="store_true", help="1 sheet of cards + legend")
    b.add_argument("--html-only", dest="html_only", action="store_true", help="skip PDF printing")
    b.set_defaults(fn=cmd_build)

    e = sub.add_parser("export", help="stand-alone zip of engine + one theme")
    e.add_argument("--theme", required=True); e.add_argument("--generation")
    e.set_defaults(fn=cmd_export)

    c = sub.add_parser("caller", help="(re)make the caller app for a saved set")
    c.add_argument("--config", required=True)
    c.set_defaults(fn=cmd_caller)

    sub.add_parser("index", help="rebuild library/index.json + per-picture SVGs").set_defaults(fn=cmd_index)
    sub.add_parser("status", help="do the built files still match the source? (writes nothing)").set_defaults(fn=cmd_status)

    n = sub.add_parser("new-theme", help="start an empty theme pack")
    n.add_argument("slug"); n.add_argument("--name", required=True)
    n.set_defaults(fn=cmd_new_theme)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
