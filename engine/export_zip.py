"""`export`: a stand-alone zip of the engine and one theme."""
import os
import zipfile

from .theme import ROOT, Theme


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
            if f.endswith((".py", ".js")):      # .js: qr.js (in the caller page) and offline_worker.js (sw.js) are read by the build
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
