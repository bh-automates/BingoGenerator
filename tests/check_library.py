#!/usr/bin/env python3
"""Library check - run on every pull request (and locally: python3 tests/check_library.py).

For every theme in library/:
  * theme.json loads, every preset only lists pictures that are drawn
  * every picture renders to SVG
library/featured.json names saved themes / presets.
For every saved set (generations/<name>/):
  * settings.json rebuilds without errors
  * the rebuilt cards are IDENTICAL to the committed game.json (so printed cards stay valid;
    make_cards() already guarantees distinct cards, each column from its own letter)
Prints one line when everything passes; otherwise each problem, and exits with status 1.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine.theme import Theme, list_themes, LIBRARY   # noqa: E402
from engine.planner import LETTERS               # noqa: E402
import generate                                  # noqa: E402

problems = []


def fail(msg):
    problems.append(msg)


themes = list_themes()
sets = 0
for slug in themes:
    try:
        t = Theme(slug)
    except BaseException as e:   # SystemExit included
        fail(f"{slug}: theme won't load: {e}")
        continue
    for pname, p in t.meta.get("presets", {}).items():
        style = p.get("style")
        if style and style not in t.styles:
            fail(f"{slug} preset '{pname}' uses drawing style '{style}', which icons.py doesn't define")
            continue
        missing = [n for n in (p.get("icons") or []) if n not in t.style_icons(style)]
        if missing:
            fail(f"{slug} preset '{pname}' lists pictures that aren't drawn: {missing}")
    # Colors must be six-digit hex: the caller reads them to deepen a pale color until text on it reads.
    for where, look in [("theme", t.meta.get("look", {}))] + [(f"preset '{n}'", p.get("look", {})) for n, p in t.meta.get("presets", {}).items()]:
        flat = {k: v for k, v in look.items() if k.endswith("_color") or k.startswith("frame_")}
        flat.update({f"letter {L}": c for L, c in (look.get("letter_colors") or {}).items()})
        for k, v in flat.items():
            if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(v)):
                fail(f"{slug} {where}: look color {k} is '{v}'; write it as six-digit hex like #C8102E")
    for pname, p in t.meta.get("presets", {}).items():
        cats = t.categories(p)
        if not cats:
            continue
        if sorted(cats) != sorted(LETTERS):
            fail(f"{slug} preset '{pname}': categories must cover exactly B, I, N, G and O")
        listed = [n for c in cats.values() for n in c["pictures"]]
        if len(listed) != len(set(listed)):
            fail(f"{slug} preset '{pname}': a picture is in more than one category")
        drawn = t.style_icons(p.get("style"))
        for n in listed:
            if n not in drawn:
                fail(f"{slug} preset '{pname}': category picture '{n}' isn't drawn")
    for style in [None] + list(t.styles):
        for name in t.style_icons(style):
            try:
                svg = t.icon_svg(name, "color", style)
                assert svg.startswith("<svg") and len(svg) > 100
            except Exception as e:
                fail(f"{slug} picture '{name}'{' (' + style + ')' if style else ''} doesn't render: {e}")

    gdir = os.path.join(t.dir, "generations")
    for g in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
        sp = os.path.join(gdir, g, "settings.json")
        if not os.path.isfile(sp):
            continue
        sets += 1
        try:
            _, data = generate.game_from_settings(sp, write=False)
        except BaseException as e:
            fail(f"{slug}/{g}: settings.json doesn't rebuild: {e}")
            continue
        gp = os.path.join(gdir, g, "game.json")
        if os.path.isfile(gp):
            with open(gp) as f:
                committed = json.load(f)
            if committed.get("cards") != data["cards"]:
                fail(f"{slug}/{g}: rebuilt cards differ from the committed game.json - printed cards would no longer match")
        else:
            fail(f"{slug}/{g}: game.json is missing")
        for fn in ("cards.pdf", "caller_legend.pdf"):
            if not os.path.isfile(os.path.join(gdir, g, fn)):
                fail(f"{slug}/{g}: {fn} is missing")

# A preset's own "look" (colors) must reach the printed pages and the caller, and must not leak
# into the theme's other presets.
for slug in list_themes():
    t = Theme(slug)
    for pname, p in t.meta.get("presets", {}).items():
        if not p.get("look"):
            continue
        cfg = {**generate.DEFAULTS, "theme": slug, "preset": pname}
        _, th = generate.resolve(cfg)
        got = th.look()
        for k, v in p["look"].items():
            if k == "letter_colors":
                if any(got["letter_colors"].get(L) != c for L, c in v.items()):
                    fail(f"{slug} preset '{pname}': its letter colors don't reach the build")
            elif got.get(k) != v:
                fail(f"{slug} preset '{pname}': its look '{k}' doesn't reach the build")
        th.use_preset({})
        if th.look() != {**__import__("engine.theme", fromlist=["NEUTRAL_LOOK"]).NEUTRAL_LOOK, **t.meta.get("look", {})}:
            fail(f"{slug}: clearing a preset's look doesn't restore the theme's own colors")

# The rebuild itself must refuse to change a saved set's cards (generate.py index runs it on every
# build, so it must never quietly rewrite a game.json): copy one set, change the planner, expect a refusal.
import shutil, tempfile                          # noqa: E402
import glob                                      # noqa: E402
saved = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(LIBRARY, "*", "generations", "*", "settings.json")))
if saved:
    tmp = tempfile.mkdtemp(prefix="bingo-guard-")
    try:
        copy = os.path.join(tmp, "set")
        shutil.copytree(saved[0], copy)
        before = open(os.path.join(copy, "game.json"), "rb").read()
        real = generate.make_cards
        generate.make_cards = lambda *a, **k: [{L: c[L][::-1] for L in c} for c in real(*a, **k)]   # every column reversed
        try:
            generate.game_from_settings(os.path.join(copy, "settings.json"))
            fail("generate.py index would rewrite a saved set's game.json with different cards (it must refuse)")
        except SystemExit:
            if open(os.path.join(copy, "game.json"), "rb").read() != before:
                fail("generate.py index refused to change a saved set's cards but still rewrote its game.json")
        finally:
            generate.make_cards = real
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

# library/featured.json (the first-visit game by month) must name saved themes / presets.
fpath = os.path.join(LIBRARY, "featured.json")
if os.path.isfile(fpath):
    try:
        with open(fpath) as f:
            feat = json.load(f)
        all_games = []
        for d in saved:
            if os.path.isfile(os.path.join(d, "game.json")):
                g = json.load(open(os.path.join(d, "game.json")))
                g.setdefault("preset", json.load(open(os.path.join(d, "settings.json"))).get("preset"))   # older files
                all_games.append(g)
        specs = dict(feat.get("by_month") or {}, otherwise=feat.get("otherwise"))
        for k, v in specs.items():
            if k != "otherwise" and not (str(k).isdigit() and 1 <= int(k) <= 12):
                fail(f"featured.json: '{k}' isn't a month number 1-12")
            if v is not None and not generate.pick_featured(v, all_games):
                fail(f"featured.json: '{v}' ({k}) doesn't match a saved set (use theme or theme/preset)")
    except Exception as e:
        fail(f"featured.json won't load: {e}")

if problems:
    print(f"library: {len(problems)} problem(s)")
    for p in problems:
        print("  " + p)
    sys.exit(1)
print(f"library: {len(themes)} themes, {sets} saved sets OK.")
