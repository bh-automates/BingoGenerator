#!/usr/bin/env python3
"""Library check - run on every pull request (and locally: python3 tests/check_library.py).

For every theme in library/:
  * theme.json loads, every preset only lists pictures that are drawn
  * every picture renders to SVG
library/featured.json names saved themes / presets.
For every saved set (generations/<name>/):
  * settings.json rebuilds without errors
  * the rebuilt cards are IDENTICAL to the set's cards.json, the record of what was printed
    (make_cards() already guarantees distinct cards, each column from its own letter)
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
from engine.fonts import FONTS, FAMILIES, FONT_DIR, unknown_families   # noqa: E402
from engine import build_set, card_record, library_index   # noqa: E402

problems = []


def fail(msg):
    problems.append(msg)


# The fonts table: every file is in fonts/, with its own licence file beside it.
for family, _weight, _style, name, licence in FONTS:
    if not os.path.isfile(os.path.join(FONT_DIR, name)):
        fail(f"fonts: {name} ({family}) is in the table in engine/fonts.py but not in fonts/")
    lp = os.path.join(FONT_DIR, "licenses", licence)
    if not os.path.isfile(lp) or os.path.getsize(lp) < 500:
        fail(f"fonts: the licence for {family}, fonts/licenses/{licence}, is missing or empty")

themes = list_themes()
sets = 0
built = []      # every saved set's game data, as rebuilt from its settings.json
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
    # Fonts must come with the repo, or a set would print differently on a computer that lacks one:
    # every font a look names, and every font a picture's own words use, has a row in engine/fonts.py.
    for where, look in [("theme", t.meta.get("look", {}))] + [(f"preset '{n}'", p.get("look", {})) for n, p in t.meta.get("presets", {}).items()]:
        for k in ("title_font", "free_bottom_font"):
            if k in look and look[k] not in FAMILIES:
                fail(f"{slug} {where}: {k} is '{look[k]}', which isn't in the fonts table (engine/fonts.py: add its file to fonts/ and a row)")
    drawn = [t.icon_svg(n, "color", st) for st in [None] + list(t.styles) for n in t.style_icons(st)]
    drawn += [t.scene_svg(n, "check", "color") for n in t.scenes]
    for fam in unknown_families("".join(drawn)):
        fail(f"{slug}: a picture's words use the font '{fam}', which isn't in the fonts table (engine/fonts.py)")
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
            _, data = build_set.game_from_settings(sp, write=False)
        except BaseException as e:
            fail(f"{slug}/{g}: settings.json doesn't rebuild: {e}")
            continue
        built.append(data)
        rp = os.path.join(gdir, g, card_record.CARDS_FILE)
        if os.path.isfile(rp):
            with open(rp, encoding="utf-8") as f:
                text = f.read()
            if json.loads(text).get("cards") != data["cards"]:
                fail(f"{slug}/{g}: rebuilt cards differ from its {card_record.CARDS_FILE} - printed cards would no longer match")
            elif text != card_record.cards_record(data["cards"]):
                fail(f"{slug}/{g}: {card_record.CARDS_FILE} isn't in the form generate.py writes (it is never edited by hand)")
        else:
            fail(f"{slug}/{g}: {card_record.CARDS_FILE} (the record of its printed cards) is missing; "
                 "`build ... --save-as` writes it with the PDFs (a set saved before it existed, with its game.json still there, "
                 "gets it from `python3 generate.py index`)")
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
        cfg = {**build_set.DEFAULTS, "theme": slug, "preset": pname}
        _, th = build_set.resolve(cfg)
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

# The rebuild itself must never change or invent a saved set's cards (generate.py index runs it on
# every build): copy one set, then try each way it could go wrong. Every one must be refused, with
# the record and the built game file left exactly as they were.
import shutil, tempfile                          # noqa: E402
import glob                                      # noqa: E402
import subprocess                                # noqa: E402
saved = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(LIBRARY, "*", "generations", "*", "settings.json")))


def guard_case(what, prepare, change_planner):
    tmp = tempfile.mkdtemp(prefix="bingo-guard-")
    real = build_set.make_cards
    try:
        copy = os.path.join(tmp, "set")
        shutil.copytree(saved[0], copy)
        prepare(copy)
        names = (card_record.CARDS_FILE, "game.json")
        before = [open(os.path.join(copy, n), "rb").read() if os.path.isfile(os.path.join(copy, n)) else None for n in names]
        if change_planner:
            build_set.make_cards = lambda *a, **k: [{L: c[L][::-1] for L in c} for c in real(*a, **k)]   # every column reversed
        try:
            build_set.game_from_settings(os.path.join(copy, "settings.json"))
            fail(f"generate.py index would write a saved set {what} (it must refuse)")
        except SystemExit:
            after = [open(os.path.join(copy, n), "rb").read() if os.path.isfile(os.path.join(copy, n)) else None for n in names]
            if after != before:
                fail(f"generate.py index refused a saved set {what} but still changed its files")
    finally:
        build_set.make_cards = real
        shutil.rmtree(tmp, ignore_errors=True)


def no_cards_list(copy):
    with open(os.path.join(copy, card_record.CARDS_FILE), "w", encoding="utf-8") as f:
        f.write('{"about": "no cards here"}')


if saved and os.path.isfile(os.path.join(saved[0], card_record.CARDS_FILE)):
    guard_case("whose rebuilt cards differ from its record", lambda copy: None, True)
    guard_case("whose record is gone, from a changed planner",
               lambda copy: os.remove(os.path.join(copy, card_record.CARDS_FILE)), True)
    guard_case("that has no record of its printed cards at all",
               lambda copy: [os.remove(os.path.join(copy, n)) for n in (card_record.CARDS_FILE, "game.json") if os.path.isfile(os.path.join(copy, n))], False)
    guard_case("whose record holds no list of cards", no_cards_list, True)

# An existing set's record never changes: every cards.json that main already has must be byte for
# byte the same here. (Skipped where git or origin/main isn't there, e.g. a downloaded zip; the
# workflow fetches origin/main for pull requests so that it runs there.)
try:
    listed = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "--name-only", "origin/main", "library"],
                            capture_output=True, text=True)
    for rel in (listed.stdout.split("\n") if listed.returncode == 0 else []):
        if rel.endswith("/" + card_record.CARDS_FILE):
            on_main = subprocess.run(["git", "-C", ROOT, "show", "origin/main:" + rel], capture_output=True).stdout
            here = os.path.join(ROOT, rel)
            if not os.path.isfile(here):
                fail(f"{rel}: main has this record of printed cards and it is gone here")
            elif open(here, "rb").read() != on_main:
                fail(f"{rel}: this record of printed cards differs from main's. A saved set's cards never change; "
                     "save the new cards as a new set")
except OSError:
    pass

# library/featured.json (the first-visit game by month) must name saved themes / presets.
fpath = os.path.join(LIBRARY, "featured.json")
if os.path.isfile(fpath):
    try:
        with open(fpath) as f:
            feat = json.load(f)
        all_games = built      # as the rebuild will see them (a new set has no game.json yet)
        specs = dict(feat.get("by_month") or {}, otherwise=feat.get("otherwise"))
        for k, v in specs.items():
            if k != "otherwise" and not (str(k).isdigit() and 1 <= int(k) <= 12):
                fail(f"featured.json: '{k}' isn't a month number 1-12")
            if v is not None and not library_index.pick_featured(v, all_games):
                fail(f"featured.json: '{v}' ({k}) doesn't match a saved set (use theme or theme/preset)")
    except Exception as e:
        fail(f"featured.json won't load: {e}")

if problems:
    print(f"library: {len(problems)} problem(s)")
    for p in problems:
        print("  " + p)
    sys.exit(1)
print(f"library: {len(themes)} themes, {sets} saved sets OK.")
