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
import datetime
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine.theme import Theme, list_themes, LIBRARY          # noqa: E402
from engine.svgkit import FINISHES                             # noqa: E402
from engine.planner import plan_columns, category_columns, make_cards, LETTERS   # noqa: E402
from engine.pages import cards_html, legend_html               # noqa: E402
from engine.pdf import html_to_pdf                             # noqa: E402
from engine.caller import game_data, caller_html, app_icon_svg, TEMPLATE # noqa: E402

DEFAULTS = {
    "theme": None,              # required: a folder in library/
    "preset": None,             # icon list inside the theme (None = theme's default_preset)
    "icons": None,              # explicit icon list (priority order) - overrides the preset
    "style": None,              # drawing style, for themes drawn several ways (None = preset's)
    "orientation": "landscape", # landscape (tall cards, square cells) | portrait (wide cards)
    "finish": "color",          # color | pastel | grayscale | coloring | sketch
    "per_letter": 8,            # difficulty: pictures per letter, 6-15 (7-12 picture bingo; 15 = full 75-ball bingo)
    "cards": 30,
    "header": True,             # title text on each card
    "header_picture": True,     # scene behind the title (if the theme has scenes)
    "scenes": None,             # scene names to rotate (None = preset's / theme's list)
    "fix_letters": True,        # a picture starting with B/I/N/G/O goes in that column
    "alpha": True,              # A-Z column plan (off = random)
    "labels": True,             # picture names on the cards
    "free_space": True,         # FREE center square
    "title": None, "subtitle": None, "free_top": None, "free_bottom": None,
    "column_seed": 2026,        # only matters when the plan is random
    "card_seed": 1225,          # change for a different set of cards
}
BOOL_KEYS = ["header", "header_picture", "fix_letters", "alpha", "labels", "free_space"]


# ------------------------------------------------------------------ built files
# Every file `index` makes goes through put(), so that:
#   * a file whose content hasn't changed is left alone (the same source builds the same files on
#     any day and any computer);
#   * `status` can run the same build without writing, and list what it would change.
DRY = False          # True while `status` runs: compare only, write nothing
WOULD_CHANGE = []    # repo-relative paths whose built content differs from the file on disk
DATE_STAMP = re.compile(r'"updated": "\d{4}-\d\d-\d\d"')


def put(path, data, dated=False):
    """Write a built file only if its content changed. dated=True is for caller pages, which carry
    the day they were built ("library updated ..." in Game Setup): a page that differs from the
    saved one only in that date keeps the saved page, so the date means "last changed"."""
    raw = data.encode("utf-8") if isinstance(data, str) else data
    old = None
    if os.path.isfile(path):
        with open(path, "rb") as f:
            old = f.read()
    if old is not None and dated:
        stamp = DATE_STAMP.search(old.decode("utf-8", "replace"))
        if stamp and DATE_STAMP.sub(stamp.group(0), data, count=1).encode("utf-8") == old:
            return old.decode("utf-8")
    if raw != old:
        WOULD_CHANGE.append(os.path.relpath(path, ROOT))
        if not DRY:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(raw)
    return data


# ------------------------------------------------------------------ settings
def resolve(cfg):
    theme = Theme(cfg["theme"])
    preset_name, preset = theme.preset(cfg["preset"])
    cfg["preset"] = preset_name
    theme.use_preset(preset)          # the preset's own colors, if it has any
    text = {**theme.meta.get("text", {}), **preset.get("text", {})}
    # Card title = "<theme name>" + "Picture Bingo" unless the theme/preset/config says otherwise,
    # so a new theme never inherits another theme's wording.
    fallback = {"title": theme.meta.get("name") or theme.slug.replace("-", " ").title(),
                "subtitle": "Picture Bingo", "free_top": "FREE", "free_bottom": ""}
    for key in ("title", "subtitle", "free_top", "free_bottom"):
        if cfg[key] is None:
            cfg[key] = text.get(key) or fallback[key]
    if cfg["scenes"] is None:
        cfg["scenes"] = preset.get("scenes", theme.meta.get("scenes", []))
    # categories per column (optional, per preset): not a saved setting, it comes with the preset
    cfg["_categories"] = theme.categories(preset)
    if not cfg["icons"]:
        cfg["icons"] = preset.get("icons") or (
            [n for L in LETTERS for n in cfg["_categories"][L]["pictures"]] if cfg["_categories"] else [])
    if cfg["style"] is None:
        cfg["style"] = preset.get("style")
    if cfg["style"] and cfg["style"] not in theme.styles:
        raise SystemExit(f"Theme '{theme.slug}' has no drawing style '{cfg['style']}'. Styles: {', '.join(theme.styles) or 'none'}")
    drawn = theme.style_icons(cfg["style"])
    missing = [n for n in cfg["icons"] if n not in drawn]
    if missing:
        raise SystemExit(f"Not drawn yet in library/{theme.slug}/icons.py: {missing}")
    bad = [s for s in cfg["scenes"] if s not in theme.scenes]
    if bad:
        raise SystemExit(f"Unknown scenes {bad}; theme has: {list(theme.scenes)}")
    if cfg["finish"] not in FINISHES:
        raise SystemExit(f"finish must be one of {FINISHES}")
    if not 6 <= cfg["per_letter"] <= 15:
        # 5 per letter would put the same pictures on every card (each column uses 5 of its 5)
        raise SystemExit("per_letter must be between 6 and 15 (15 = full 75-ball bingo)")
    return cfg, theme


def plan(cfg, theme):
    """The column plan: the preset's categories per column if it has them, otherwise the usual rules."""
    if cfg.get("_categories"):
        return category_columns(cfg["_categories"], cfg["per_letter"])
    return plan_columns(cfg["icons"], cfg["per_letter"], cfg["fix_letters"], cfg["alpha"], cfg["column_seed"])


def settings_cfg(saved):
    """A settings dict (e.g. a saved set's settings.json) on top of DEFAULTS; unknown keys are ignored."""
    cfg = dict(DEFAULTS)
    cfg.update({k: v for k, v in saved.items() if k in DEFAULTS})
    return cfg


def make_set(cfg, count=None):
    """Settings -> (cfg, theme, groups, cards): the column plan and every card. Same settings, same cards."""
    cfg, theme = resolve(cfg)
    try:
        groups = plan(cfg, theme)
        cards = make_cards(groups, cfg["cards"] if count is None else count, cfg["free_space"], cfg["card_seed"])
    except ValueError as e:
        raise SystemExit(str(e))
    return cfg, theme, groups, cards


def build(cfg, sample=False, save_as=None, out=None, html_only=False, force=False):
    cfg, theme, groups, cards = make_set(cfg, 2 if sample else None)
    if save_as and not sample and not force and os.path.exists(os.path.join(theme.dir, "generations", save_as, "settings.json")):
        # its cards may already be printed: replacing them would stop the app matching those cards
        raise SystemExit(f"library/{theme.slug}/generations/{save_as}/ already exists. Its cards may already be printed, "
                         "so pick a new name (or add --force to replace it on purpose).")

    if save_as and not sample:
        folder = os.path.join(theme.dir, "generations", save_as)
    else:
        folder = out or os.path.join(ROOT, "output", theme.slug)
    os.makedirs(folder, exist_ok=True)
    tag = "_SAMPLE" if sample else ""
    files = {}
    for kind, html in (("cards", cards_html(cfg, theme, cards)), ("caller_legend", legend_html(cfg, theme, groups))):
        base = os.path.join(folder, f"{kind}{tag}")
        with open(base + ".html", "w") as f:
            f.write(html)
        if html_only:
            files[kind] = base + ".html"
        else:
            files[kind] = html_to_pdf(base + ".html", base + ".pdf")
            if save_as:
                os.remove(base + ".html")   # PDFs + settings are enough to keep; HTML rebuilds from settings

    saved = bool(save_as and not sample)
    data = game_data(cfg, theme, groups, cards, save_as if saved else None, set_files(folder) if saved else None)
    if saved:   # the record of what is about to be printed (--force is the only way to replace one)
        with open(os.path.join(folder, CARDS_FILE), "w", encoding="utf-8") as f:
            f.write(cards_record(data["cards"]))
    with open(os.path.join(folder, f"game{tag}.json"), "w") as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(folder, f"caller{tag}.html"), "w") as f:
        f.write(caller_html([(theme, [data])], source=repo_source(),
                            page_dir=set_files(folder)["folder"] if saved else ""))
    files["caller"] = os.path.join(folder, f"caller{tag}.html")

    record = {k: cfg[k] for k in DEFAULTS}
    record["icons"] = ([n for L in LETTERS for n in groups[L]] if cfg.get("_categories")
                       else cfg["icons"][:5 * cfg["per_letter"]])
    record["columns"] = groups
    record["created"] = datetime.date.today().isoformat()
    with open(os.path.join(folder, f"settings{tag}.json"), "w") as f:
        json.dump(record, f, indent=2)

    print(f"Theme: {theme.meta.get('name', theme.slug)}  preset: {cfg['preset']}")
    for L in LETTERS:
        print(f"  {L}: {', '.join(groups[L])}")
    print(f"{len(cards)} cards -> {files['cards']}")
    print(f"legend   -> {files['caller_legend']}")
    print(f"caller   -> {files['caller']}")
    if save_as and not sample:
        write_index()
    return folder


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


def set_files(folder):
    """Repo-relative paths of a saved set's PDFs (only those that exist)."""
    rel = os.path.relpath(os.path.abspath(folder), ROOT).replace(os.sep, "/")
    out = {"folder": rel}
    for key, fn in (("cards", "cards.pdf"), ("legend", "caller_legend.pdf")):
        if os.path.isfile(os.path.join(folder, fn)):
            out[key] = f"{rel}/{fn}"
    return out


def repo_source():
    """Where the games come from, shown in the caller's Source line: bingo.json's "repo"
    (or else the git remote, as a web link) + today's date."""
    repo = None
    cfg_path = os.path.join(ROOT, "bingo.json")
    if os.path.isfile(cfg_path):
        with open(cfg_path) as f:
            repo = json.load(f).get("repo")
        if repo:
            return {"repo": repo.rstrip("/"), "updated": datetime.date.today().isoformat(), "app": app_version()}
    try:
        url = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
        m = re.search(r"github\.com[:/]+([^/]+)/([^/.\s]+)", url)
        if m:
            repo = f"https://github.com/{m.group(1)}/{m.group(2)}"
    except Exception:
        pass
    return {"repo": repo, "updated": datetime.date.today().isoformat(), "app": app_version()}


def app_version():
    """A short id for the caller app's code (engine/caller.py, engine/qr.js and the page source in
    src/, joined in src/order.txt's order): it changes only when the app changes, so the Source
    line shows which version a page is running."""
    h = hashlib.sha1()
    for name in ("caller.py", "qr.js"):
        with open(os.path.join(ROOT, "engine", name), "rb") as f:
            h.update(f.read())
    h.update(TEMPLATE.encode("utf-8"))    # the joined page: how src/ is cut into files doesn't matter
    return h.hexdigest()[:7]


# ------------------------------------------------------------------ the record of printed cards
# One row is one printed card: its 25 squares, left to right and top to bottom (null = FREE).
# cards.json is written when a set is saved and is the record of what was printed: nothing in a
# rebuild changes it (only `build --save-as NAME --force` replaces a set on purpose). game.json and
# caller.html are built files, made again from settings.json on every `index`, and every rebuild's
# cards must equal the record.
CARDS_FILE = "cards.json"
CARDS_ABOUT = ("This set's cards exactly as printed: one row per card, 25 squares left to right and top to "
               "bottom, null = FREE. Never edit it: every rebuild is checked against it.")


def cards_record(cards):
    """The text of a set's cards.json (one card per line, so a changed card shows up as one changed line)."""
    rows = ",\n".join("  " + json.dumps(card, ensure_ascii=False) for card in cards)
    return '{\n "about": %s,\n "cards": [\n%s\n ]\n}\n' % (json.dumps(CARDS_ABOUT), rows)


def printed_cards(folder):
    """A saved set's printed cards: from cards.json, or (a set saved before cards.json existed) from
    the game.json that was saved with it. Stops if the set has neither, or one with no card list:
    a rebuild must never invent the record of what was printed."""
    where = os.path.relpath(folder, ROOT)
    for name in (CARDS_FILE, "game.json"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                cards = json.load(f).get("cards")
            if not (isinstance(cards, list) and cards and all(isinstance(c, list) and len(c) == 25 for c in cards)):
                raise SystemExit(f"{where}: its {name} holds no list of cards, so there is nothing to hold the rebuild to. "
                                 "Nothing was written. Restore the file (git checkout).")
            return cards
    raise SystemExit(f"{where}: it has no {CARDS_FILE}, the record of its printed cards. Nothing was written. "
                     "A saved set gets one from `python3 generate.py build ... --save-as NAME`, with its PDFs.")


def game_from_settings(settings_path, write=True):
    """Rebuild a saved set's game data from its settings.json (deterministic: same seeds -> same cards).
    Writes game.json + caller.html next to it. Returns (theme, data). Refuses to write anything if the
    rebuilt cards differ from the set's record of printed cards (cards.json)."""
    with open(settings_path) as f:
        cfg, theme, groups, cards = make_set(settings_cfg(json.load(f)))
    folder = os.path.dirname(os.path.abspath(settings_path))
    files = set_files(folder)
    data = game_data(cfg, theme, groups, cards, os.path.basename(folder), files)
    if write:
        if printed_cards(folder) != data["cards"]:
            raise SystemExit(f"{os.path.relpath(folder, ROOT)}: the rebuilt cards differ from its {CARDS_FILE}, so printed "
                             "cards would no longer match. Nothing was written. Undo the change to the planner, seeds "
                             "or pictures (or save the new cards as a new set).")
        if not os.path.isfile(os.path.join(folder, CARDS_FILE)):   # a set saved before the record had its own file:
            put(os.path.join(folder, CARDS_FILE), cards_record(data["cards"]))   # its game.json was the record, and matches
        put(os.path.join(folder, "game.json"), json.dumps(data, indent=1))
        put(os.path.join(folder, "caller.html"),
            caller_html([(theme, [data])], source=repo_source(), page_dir=files["folder"]), dated=True)
    return theme, data


def cmd_caller(args):
    game_from_settings(args.config)
    print("caller ->", os.path.join(os.path.dirname(os.path.abspath(args.config)), "caller.html"))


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


def write_app_files(page):
    """Make the library caller installable (GitHub Pages): app icons, manifest, offline service worker.
    page: the library caller's HTML; with the tour and the other kept files it names the offline cache."""
    app = os.path.join(ROOT, "app")
    for name, maskable in (("icon.svg", False), ("icon-maskable.svg", True)):
        put(os.path.join(app, name), app_icon_svg(maskable))
    # PNG icons need a rasteriser; if none is installed the committed PNGs are kept as they are.
    rsvg = shutil.which("rsvg-convert")
    if rsvg and not DRY:
        for out, src, size in (("icon-192.png", "icon.svg", 192), ("icon-512.png", "icon.svg", 512),
                               ("icon-maskable-512.png", "icon-maskable.svg", 512), ("apple-touch-icon.png", "icon-maskable.svg", 180)):
            subprocess.run([rsvg, "-w", str(size), "-h", str(size), "-o", os.path.join(app, out), os.path.join(app, src)], check=True)
    manifest = {
        "id": "./", "name": "Picture Bingo Caller", "short_name": "Bingo Caller",
        "description": "Call picture bingo games: random calls, read-aloud, master board and card checker.",
        "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
        "background_color": "#ffffff", "theme_color": "#C8102E",
        "icons": [{"src": "app/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "app/icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "app/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
                  {"src": "app/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }
    put(os.path.join(ROOT, "manifest.webmanifest"), json.dumps(manifest, indent=2))
    # worked out after the icons above are written, so a second build gives the same name
    version = hashlib.sha1(page.encode() + tour_bytes() + kept_files_digest()).hexdigest()[:10]
    put(os.path.join(ROOT, "sw.js"), SERVICE_WORKER.replace("__VERSION__", version))
    print("app    -> manifest.webmanifest, sw.js, app/ icons")


# Offline support for the installed app. The page itself is fetched fresh when online
# (so new sets show up), PDFs/game files/fonts are cached the first time they're opened.
def kept_files_digest():
    """A digest of the other files the offline worker keeps once opened (each saved set's PDFs and
    game.json, and the app icons). It goes into the cache name with the page and the tour, so a
    reprinted PDF or a changed icon reaches installed phones even when the page itself is unchanged."""
    h = hashlib.sha1()
    paths = sorted(glob.glob(os.path.join(LIBRARY, "*", "generations", "*", "*.pdf"))
                   + glob.glob(os.path.join(LIBRARY, "*", "generations", "*", "game.json"))
                   + glob.glob(os.path.join(ROOT, "app", "*")))
    for path in paths:
        h.update(os.path.relpath(path, ROOT).replace(os.sep, "/").encode())
        with open(path, "rb") as f:
            h.update(hashlib.sha1(f.read()).digest())
    return h.digest()


def tour_bytes():
    """The How It Works page (tour.html) and its pictures in tour/. They are not in the offline worker's
    install list (every guest phone that scans the QR code installs it); the worker saves them the first
    time the tour is opened. Their bytes go into the cache name so a changed picture is fetched again."""
    data = b""
    page = os.path.join(ROOT, "tour.html")
    if os.path.isfile(page):
        with open(page, "rb") as f:
            data += f.read()
    pics = os.path.join(ROOT, "tour")
    if os.path.isdir(pics):
        for name in sorted(os.listdir(pics)):
            if os.path.isfile(os.path.join(pics, name)):
                with open(os.path.join(pics, name), "rb") as f:
                    data += f.read()
    return data


SERVICE_WORKER = """// Picture Bingo Caller - offline support (generated by generate.py index)
const CACHE = 'bingo-caller-__VERSION__';
const CORE = ['./', './index.html', './manifest.webmanifest', './app/icon.svg', './app/icon-192.png', './app/icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
// Pages: always ask GitHub for the newest copy. GitHub Pages tells browsers a page stays fresh for
// 10 minutes (max-age=600), so a plain fetch could hand back the old version right after a merge;
// "no-cache" makes the browser check with GitHub every time (an unchanged page is a tiny 304 reply).
// Offline, or a network slower than 4 seconds, gets the last saved copy, so a party never waits.
const PAGE_WAIT = 4000;
function freshPage(req) {
  const net = fetch(req.url, {cache: 'no-cache', credentials: 'same-origin'}).then(res => {
    if (res.redirected) return fetch(req);              // e.g. /BingoGenerator -> /BingoGenerator/
    if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  });
  return caches.match(req).then(saved => {
    if (!saved) return net.catch(() => caches.match('./index.html'));
    const slow = new Promise(r => setTimeout(() => r(saved), PAGE_WAIT));
    return Promise.race([net.catch(() => saved), slow]);
  });
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isPage = req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('.html');
  if (isPage && url.origin === location.origin) {          // network first, offline fallback
    e.respondWith(freshPage(req));
    return;
  }
  const fonts = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin === location.origin || fonts) {             // cache first, then network (and remember it)
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok || res.type === 'opaque') { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
      return res;
    })));
  }
});
"""


def build_skill_zip():
    """skill/picture-bingo-generator.zip - ready to upload in Claude (Customize > Skills > Upload a skill).
    The zip holds the skill folder at its root, as Claude expects."""
    src = os.path.join(ROOT, "skill", "picture-bingo-generator")
    if not os.path.isdir(src):
        return
    out = os.path.join(ROOT, "skill", "picture-bingo-generator.zip")
    # Stored (not compressed) with a fixed date, so the same skill text gives the same zip on any
    # computer and any day: compressed bytes differ between zlib versions.
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for base, dirs, files in os.walk(src):
            dirs.sort()
            for fn in sorted(files):
                full = os.path.join(base, fn)
                info = zipfile.ZipInfo(os.path.relpath(full, os.path.dirname(src)).replace(os.sep, "/"), (1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.create_system = 3      # the same bytes whichever system builds it
                with open(full, "rb") as f:
                    z.writestr(info, f.read())
    put(out, buf.getvalue())
    print("skill  -> skill/picture-bingo-generator.zip")


def cmd_index(_args):
    write_index()


def cmd_status(_args):
    """Do the built files in the repo (index.html, every caller.html, sw.js, library/index.json ...)
    still match the source? Runs the same build as `index` without writing anything. On main this
    should say ok; on a branch the built files are expected to lag (GitHub rebuilds them after a merge)."""
    global DRY
    DRY = True
    del WOULD_CHANGE[:]
    out = sys.stdout
    sys.stdout = io.StringIO()      # the build's own progress lines aren't the answer
    try:
        write_index()
    finally:
        sys.stdout = out
        DRY = False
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
