"""Making a set: settings -> column plan and cards -> printed sheets, game.json and caller.html.

Settings are merged lowest -> highest: DEFAULTS, theme.json, the preset, a --config file, then
command-line flags.
"""
import datetime
import json
import os

from .built_files import ROOT, put
from .caller import game_data, caller_html
from .card_record import CARDS_FILE, cards_record, printed_cards
from .pages import cards_html, legend_html
from .pdf import html_to_pdf
from .planner import plan_columns, category_columns, make_cards, LETTERS
from .svgkit import FINISHES
from .theme import Theme
from .version import repo_source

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
        from .library_index import write_index    # here, not at the top: library_index imports this file
        write_index()
    return folder


def set_files(folder):
    """Repo-relative paths of a saved set's PDFs (only those that exist)."""
    rel = os.path.relpath(os.path.abspath(folder), ROOT).replace(os.sep, "/")
    out = {"folder": rel}
    for key, fn in (("cards", "cards.pdf"), ("legend", "caller_legend.pdf")):
        if os.path.isfile(os.path.join(folder, fn)):
            out[key] = f"{rel}/{fn}"
    return out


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
