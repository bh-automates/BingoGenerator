#!/usr/bin/env python3
"""Before/after check that printed and on-screen output did not change.

    python3 tests/snapshot.py capture DIR     # render everything into DIR
    python3 tests/snapshot.py compare A B     # one line if identical; the differences if not

capture renders, for every saved set: the cards and caller's sheets (master sheet + calling cards)
as HTML, and the same pages printed to PDF and rasterised (needs pdftoppm); the set's game data;
and screenshots of the caller app (index.html, one per-set caller.html, and a player card) in
fixed states at 390x844, 844x390 and 1600x900, with calls seeded so runs repeat exactly. The one value left out is the app version in Game Setup's
Source line: it is a hash of the app's code, so it changes with every code change on purpose.
Run capture on main (or before a refactor), again after, then compare. compare writes a red
overlay of each changed picture to B/_diff/. Use it for refactors that must not change output;
it isn't part of the fast or full check.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def capture(out):
    import generate
    from engine.pages import cards_html, legend_html
    from engine.planner import make_cards
    from engine.pdf import html_to_pdf, find_browser
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    subprocess.run([sys.executable, os.path.join(ROOT, "generate.py"), "index"], check=True, stdout=subprocess.DEVNULL)
    tmp = tempfile.mkdtemp(prefix="bingo-snap-")
    try:
        for sp in sorted(glob.glob(os.path.join(ROOT, "library", "*", "generations", "*", "settings.json"))):
            tag = os.path.basename(os.path.dirname(sp))
            with open(sp) as f:
                saved = json.load(f)
            cfg = dict(generate.DEFAULTS)
            cfg.update({k: v for k, v in saved.items() if k in generate.DEFAULTS})
            cfg, theme = generate.resolve(cfg)
            groups = generate.plan(cfg, theme)
            cards = make_cards(groups, cfg["cards"], cfg["free_space"], cfg["card_seed"])
            _, data = generate.game_from_settings(sp, write=False)
            with open(os.path.join(out, f"{tag}.game.json"), "w") as f:
                json.dump(data, f, indent=1, sort_keys=True)
            for kind, html in (("cards", cards_html(cfg, theme, cards)), ("legend", legend_html(cfg, theme, groups))):
                with open(os.path.join(out, f"{tag}.{kind}.html"), "w") as f:
                    f.write(html)
                page = os.path.join(tmp, f"{tag}.{kind}.html")
                shutil.copy(os.path.join(out, f"{tag}.{kind}.html"), page)
                pdf = html_to_pdf(page, page[:-5] + ".pdf")
                subprocess.run(["pdftoppm", "-r", "40", "-png", pdf, os.path.join(out, f"{tag}.{kind}")], check=True)
        play = "christmas%2F2026-11-27-christ-centered-30-cards&win=line,x&card=7"
        per_set = os.path.join(ROOT, "library", "christmas", "generations", "2026-11-27-classic-winter-30-cards", "caller.html")
        subprocess.run(["node", os.path.join(ROOT, "tests", "snapshot_screens.js"), find_browser(), out,
                        os.path.join(ROOT, "index.html"), per_set, os.path.join(ROOT, "index.html") + "?play=" + play], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"captured {len(os.listdir(out))} files -> {out}")


def compare(a, b):
    from PIL import Image, ImageChops
    names_a, names_b = set(os.listdir(a)) - {"_diff"}, set(os.listdir(b)) - {"_diff"}
    bad = [f"only in {a}: {n}" for n in sorted(names_a - names_b)] + [f"only in {b}: {n}" for n in sorted(names_b - names_a)]
    diff_dir = os.path.join(b, "_diff")
    shutil.rmtree(diff_dir, ignore_errors=True)
    for n in sorted(names_a & names_b):
        pa, pb = os.path.join(a, n), os.path.join(b, n)
        if n.endswith(".png"):
            ia, ib = Image.open(pa).convert("RGB"), Image.open(pb).convert("RGB")
            if ia.size != ib.size:
                bad.append(f"{n}: size {ia.size} -> {ib.size}")
                continue
            box = ImageChops.difference(ia, ib).getbbox()
            if box:
                os.makedirs(diff_dir, exist_ok=True)
                mask = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v else 0)
                Image.composite(Image.new("RGB", ib.size, (255, 0, 0)), ib, mask).save(os.path.join(diff_dir, n))
                bad.append(f"{n}: pixels differ in {box}")
        elif open(pa, "rb").read() != open(pb, "rb").read():
            bad.append(f"{n}: content differs")
    if bad:
        print(f"snapshot: {len(bad)} difference(s)")
        for line in bad:
            print("  " + line)
        sys.exit(1)
    print(f"snapshot: {len(names_a)} files identical")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "capture":
        capture(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "compare":
        compare(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
