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

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine.theme import Theme, list_themes                    # noqa: E402
from engine.svgkit import FINISHES                             # noqa: E402
from engine import built_files                                 # noqa: E402
from engine.built_files import WOULD_CHANGE                    # noqa: E402
from engine.build_set import DEFAULTS, BOOL_KEYS, settings_cfg, build, game_from_settings   # noqa: E402
from engine.library_index import write_index                   # noqa: E402
from engine.export_zip import cmd_export                       # noqa: E402
from engine.new_theme import cmd_new_theme                     # noqa: E402

# This file is the command line only: the options, and a short function for each command
# (`export` and `new-theme` go straight to engine/export_zip.py and engine/new_theme.py).
# The work is in engine/ (build_set.py makes a set, library_index.py is `index`; AGENTS.md has the map).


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
