#!/usr/bin/env python3
"""Library check - run on every pull request (and locally: python3 tests/check_library.py).

For every theme in library/:
  * theme.json loads, every preset only lists pictures that are drawn
  * every picture renders to SVG
For every saved set (generations/<name>/):
  * settings.json rebuilds without errors
  * the rebuilt cards are IDENTICAL to the committed game.json (so printed cards stay valid)
  * every card is different, and every column only uses its own letter's pictures
Exits with status 1 (and a list of problems) if anything fails.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine.theme import Theme, list_themes      # noqa: E402
from engine.planner import LETTERS               # noqa: E402
import generate                                  # noqa: E402

problems = []


def fail(msg):
    problems.append(msg)
    print("  FAIL", msg)


for slug in list_themes():
    print(f"theme {slug}")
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
        print(f"  set {g}")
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
        keys = {tuple(sorted(n for n in c if n)) for c in data["cards"]}
        if len(keys) != len(data["cards"]):
            fail(f"{slug}/{g}: some cards are identical")
        cols = data["columns"]
        for c_i, card in enumerate(data["cards"], 1):
            for pos, n in enumerate(card):
                if n is not None and n not in cols[LETTERS[pos % 5]]:
                    fail(f"{slug}/{g}: card {c_i} has '{n}' outside its letter's column")
                    break

if problems:
    print(f"\n{len(problems)} problem(s) found.")
    sys.exit(1)
print("\nLibrary OK.")
