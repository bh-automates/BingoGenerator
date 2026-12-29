"""HTML page builders. Everything is laid out in inches with CSS, then printed
to PDF by a headless browser (see pdf.py).

  cards_html(cfg, theme, cards) -> bingo cards, 2 per letter-size sheet
      landscape: sheet sideways, two tall cards side by side, square cells,
                 name under the picture
      portrait:  sheet upright, two wide cards stacked, picture + name side by side
  legend_html(cfg, theme, groups) -> page 1 caller's master sheet (empty boxes)
                                    page 2 cut-apart calling cards (tinted, checked boxes)
"""
from .planner import LETTERS, card_rows
from .fonts import FAMILIES, font_face_css, named_families, unknown_families

# Colors/fonts come from the theme's "look" block. CSS below uses __TOKENS__
# that _skin() swaps for the theme's values.
LETTER_FONT = "font-family:'Bitter',serif;font-weight:900"   # slab serif: the I has top & bottom bars

BASE_CSS = """
html,body{background:#fff}
body{margin:0;font-family:Poppins,'DejaVu Sans',sans-serif;color:#2b2b2b;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{background:#fff;position:relative;overflow:hidden;page-break-after:always}
.page:last-child{page-break-after:auto}
"""

# Shrinks any name that doesn't fit its box (keeps big text where there's room),
# then sizes each header scene so it ends right at the B-I-N-G-O letters.
# The page carries its own fonts (engine/fonts.py), and a browser loads those a moment after the
# page: the fitting waits for every one of them, so text is measured in the font it prints in.
# It then marks the page data-fitted, which engine/pdf.py waits for before printing.
FIT_JS = """<script>
function fit(q,m,minS){document.querySelectorAll(q).forEach(e=>{let s=m;
  const box=e.parentElement, ic=e.previousElementSibling;
  const tooBig=()=>e.scrollWidth>e.clientWidth+0.5||(e.dataset.v&&e.scrollHeight>box.clientHeight-(ic?ic.offsetHeight:0));
  while(tooBig()&&s>minS){s-=0.25;e.style.fontSize=s+'pt';}});}
function fitAll(){
fit('.nm',parseFloat(document.body.dataset.nm),6.5);
fit('.row .t',parseFloat(document.body.dataset.rt),6.5);
document.querySelectorAll('.inner').forEach(i=>{const sc=i.querySelector('.scene'),l=i.querySelector('.letters');
  if(sc&&l){sc.style.height=(l.offsetTop+2)+'px';}});
document.documentElement.dataset.fitted='1';}
Promise.all([...document.fonts].map(f=>f.load())).then(fitAll,fitAll);
</script>"""


def _skin(css, look):
    for key in ("title_font", "free_bottom_font"):   # a font that isn't in the repo would print differently elsewhere
        if look[key] not in FAMILIES:
            raise SystemExit(f"The look's {key} is '{look[key]}', which isn't one of the repo's fonts ({', '.join(FAMILIES)}). "
                             "Pick one of those, or add the font's file to fonts/ and a row to engine/fonts.py.")
    for token, key in (("__FRAME_OUTER__", "frame_outer"), ("__FRAME_INNER__", "frame_inner"),
                       ("__TITLE_COLOR__", "title_color"), ("__SUBTITLE_COLOR__", "subtitle_color"),
                       ("__FREE_TOP_COLOR__", "free_top_color"), ("__FREE_BOTTOM_COLOR__", "free_bottom_color"),
                       ("__TITLE_FONT__", "title_font"), ("__FREE_FONT__", "free_bottom_font")):
        css = css.replace(token, look[key])
    return css


def _doc(css, pages, data=""):
    body = "".join(pages)
    # The page's fonts travel inside it: every family in the fonts table that a font-family in the
    # page's styles or pictures names. A first-choice font that isn't in the table would print in
    # whatever the computer has instead, so it stops the build.
    missing = unknown_families(css + body)
    if missing:
        raise SystemExit(f"This page names fonts that aren't in the repo: {', '.join(missing)}. Use one of "
                         f"{', '.join(FAMILIES)}, or add the font's file to fonts/ and a row to engine/fonts.py.")
    named = {n for names in named_families(css + body) for n in names}
    used = [f for f in FAMILIES if f in named]
    return (f"<html lang='en'><head><meta charset='utf-8'><style>{font_face_css(used)}\n{css}</style></head>"
            f"<body {data}>{body}{FIT_JS}</body></html>")


# ---------------------------------------------------------------- cards
def _card(cfg, theme, cols, num):
    finish, labels, free = cfg["finish"], cfg["labels"], cfg["free_space"]
    lc = theme.look()["letter_colors"]
    letters = "".join(f'<div class="lt" style="color:{lc[L]};border-color:{lc[L]}">{L}</div>' for L in LETTERS)
    cells = []
    for row in card_rows(cols, free):
        for name in row:
            if name is None:
                cells.append(f'<div class="cell free"><div class="fr">{cfg["free_top"]}</div>'
                             f'<div class="fs">{cfg["free_bottom"]}</div></div>')
            else:
                v = ' data-v="1"' if cfg["orientation"] == "landscape" else ""   # name sits under the icon: also limit height
                label = f'<div class="nm"{v}>{name}</div>' if labels else ""
                cells.append(f'<div class="cell">{theme.icon_svg(name, finish, cfg.get("style"))}{label}</div>')
    scene = ""
    if cfg["header_picture"] and cfg["scenes"]:
        scenes = cfg["scenes"]
        scene = theme.scene_svg(scenes[(num - 1) % len(scenes)], f"c{num}", finish)
    if cfg["header"]:
        top = (f'<div class="top"><div class="ttl">{cfg["title"]}</div><div class="ttl2">{cfg["subtitle"]}</div></div>')
    elif scene:
        top = '<div class="top band"></div>'
    else:
        top = ""
    return (f'<div class="card"><div class="inner">{scene}{top}<div class="letters">{letters}</div>'
            f'<div class="grid">{"".join(cells)}</div><div class="foot">Card #{num}</div></div></div>')


LANDSCAPE_CSS = f"""
@page{{size:11in 8.5in;margin:0}}
.page{{width:11in;height:8.5in;display:flex}}
.card{{width:5.5in;height:8.5in;box-sizing:border-box;padding:0.25in}}
.cut{{position:absolute;left:5.5in;top:0.12in;bottom:0.12in;border-left:1.5px dashed #9a9a9a}}
.cut span{{position:absolute;top:50%;transform:translate(-50%,-50%) rotate(-90deg);background:#fff;padding:0 8px;font-size:8pt;color:#888;white-space:nowrap}}
.inner{{width:100%;height:100%;box-sizing:border-box;border:3px solid __FRAME_OUTER__;border-radius:12px;padding:0.14in;background:#fff;
  outline:2px solid __FRAME_INNER__;outline-offset:-8px;display:flex;flex-direction:column;align-items:center;justify-content:center;position:relative;overflow:hidden}}
.top{{text-align:center;margin-top:-0.1in;position:relative;z-index:1}}
.top.band{{height:1.1in}}
.ttl{{font-family:'__TITLE_FONT__',serif;font-weight:700;font-size:32pt;color:__TITLE_COLOR__;line-height:1}}
.ttl2{{font-family:'__TITLE_FONT__',serif;font-weight:700;font-size:22pt;color:__SUBTITLE_COLOR__;line-height:1.15}}
.letters{{display:grid;grid-template-columns:repeat(5,0.93in);height:0.72in;margin:0.2in 0 0.08in;position:relative;z-index:1}}
.lt{{background:#fff;border:3px solid;box-sizing:border-box;margin:0 2px;{LETTER_FONT};font-size:34pt;line-height:calc(0.72in - 6px);text-align:center;border-radius:6px}}
.grid{{display:grid;grid-template-columns:repeat(5,0.93in);grid-template-rows:repeat(5,0.93in);border:2px solid #2b2b2b;position:relative;z-index:1;background:#fff}}
.cell{{border:1px solid #2b2b2b;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:2px 2px 3px;overflow:hidden;box-sizing:border-box}}
.cell .ico{{width:var(--ico);height:var(--ico);flex:0 0 auto}}
.nm{{width:100%;text-align:center;font-family:'Fira Sans',sans-serif;font-size:9.5pt;font-weight:500;line-height:1.02;margin-top:1px}}
.fr{{font-family:'Archivo Black',sans-serif;color:__FREE_TOP_COLOR__;font-size:17pt;line-height:1}}
.fs{{font-family:'__FREE_FONT__',cursive;color:__FREE_BOTTOM_COLOR__;font-size:12pt;line-height:0.95;text-align:center;margin-top:2px}}
.foot{{position:absolute;bottom:0.16in;right:0.22in;font-size:9pt;color:#666}}
"""

PORTRAIT_CSS = f"""
@page{{size:8.5in 11in;margin:0}}
.page{{width:8.5in;height:11in;display:flex;flex-direction:column}}
.card{{width:8.5in;height:5.5in;box-sizing:border-box;padding:0.22in 0.25in}}
.cut{{position:absolute;top:5.5in;left:0.15in;right:0.15in;border-top:1.5px dashed #9a9a9a}}
.cut span{{position:absolute;left:50%;transform:translate(-50%,-55%);background:#fff;padding:0 8px;font-size:8pt;color:#888}}
.inner{{width:100%;height:100%;box-sizing:border-box;border:3px solid __FRAME_OUTER__;border-radius:12px;padding:0.06in 0.12in 0.1in;background:#fff;
  outline:2px solid __FRAME_INNER__;outline-offset:-8px;display:flex;flex-direction:column;justify-content:center;position:relative;overflow:hidden}}
.top{{display:flex;justify-content:center;align-items:baseline;gap:0.12in;height:0.42in;position:relative;z-index:1}}
.top.band{{height:0.42in}}
.ttl{{font-family:'__TITLE_FONT__',serif;font-weight:700;font-size:22pt;color:__TITLE_COLOR__}}
.ttl2{{font-family:'__TITLE_FONT__',serif;font-weight:700;font-size:18pt;color:__SUBTITLE_COLOR__}}
.letters{{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;height:0.46in;margin:0.04in 0 4px;position:relative;z-index:1}}
.lt{{background:#fff;border:3px solid;box-sizing:border-box;{LETTER_FONT};font-size:25pt;line-height:calc(0.46in - 6px);text-align:center;border-radius:6px}}
.grid{{flex:1;display:grid;grid-template-columns:repeat(5,1fr);grid-template-rows:repeat(5,1fr);border:2px solid #2b2b2b;position:relative;z-index:1;background:#fff;max-height:3.98in}}
.cell{{border:1px solid #2b2b2b;display:flex;align-items:center;justify-content:var(--just);padding:0 3px;gap:3px;overflow:hidden}}
.cell .ico{{width:var(--ico);height:var(--ico);flex:0 0 auto}}
.nm{{flex:1;min-width:0;font-family:'Fira Sans',sans-serif;font-size:10.5pt;font-weight:500;line-height:1.08}}
.free{{flex-direction:column;justify-content:center;gap:0}}
.fr{{font-family:'Archivo Black',sans-serif;color:__FREE_TOP_COLOR__;font-size:22pt;line-height:1}}
.fs{{font-family:'__FREE_FONT__',cursive;color:__FREE_BOTTOM_COLOR__;font-size:14pt;line-height:1}}
.foot{{position:absolute;top:0.14in;right:0.22in;font-size:8.5pt;color:#666;z-index:1}}
"""

SCENE_CSS = """
.scene{position:absolute;top:10px;left:10px;width:calc(100% - 20px);height:1.9in;z-index:0;border-radius:6px 6px 0 0}
.ttl,.ttl2{text-shadow:0 0 4px #fff,0 0 8px #fff,0 0 2px #fff}
"""


def cards_html(cfg, theme, cards):
    land = cfg["orientation"] == "landscape"
    if land:
        ico = "0.6in" if cfg["labels"] else "0.8in"
        css = BASE_CSS + LANDSCAPE_CSS + SCENE_CSS + f":root{{--ico:{ico}}}"
        nm = 9.5
    else:
        pic = cfg["header_picture"] and bool(cfg["scenes"])
        ico = ("0.62in" if pic else "0.74in") if cfg["labels"] else ("0.6in" if pic else "0.7in")
        css = BASE_CSS + PORTRAIT_CSS + SCENE_CSS + f":root{{--ico:{ico};--just:{'flex-start' if cfg['labels'] else 'center'}}}"
        if pic:   # taller header band so the scene reads as a landscape, not a sliver
            css += ".top,.top.band{height:0.78in;align-items:center}.grid{max-height:3.5in}"
        nm = 10.5
    pages = []
    for i in range(0, len(cards), 2):
        a = _card(cfg, theme, cards[i], i + 1)
        b = _card(cfg, theme, cards[i + 1], i + 2) if i + 1 < len(cards) else '<div class="card"></div>'
        pages.append(f'<div class="page">{a}<div class="cut"><span>✂ cut here</span></div>{b}</div>')
    return _doc(_skin(css, theme.look()), pages, f'data-nm="{nm}" data-rt="10"')


# ---------------------------------------------------------------- legend
def legend_html(cfg, theme, groups):
    k, finish = cfg["per_letter"], cfg["finish"]
    lc = theme.look()["letter_colors"]
    row_in = min(0.98, 8.55 / k)                 # rows shrink so 6-15 per letter fit on one page
    ico_in = round(row_in * (0.57 if k <= 12 else 0.68), 3)   # full bingo: icon takes more of the short row
    rt = 10 if k <= 9 else 9 if k <= 12 else 8.5
    lb_master, lb_call = (13, 17) if k <= 12 else (11, 13)   # letter size on master sheet / calling cards
    css = BASE_CSS + f"""
@page{{size:8.5in 11in;margin:0}}
.page{{width:8.5in;height:11in}}
.pad{{padding:0.45in 0.5in}}
h1{{font-family:'__TITLE_FONT__',serif;color:__SUBTITLE_COLOR__;font-size:24pt;margin:0;text-align:center}}
.sub{{text-align:center;font-size:10pt;color:#666;margin:2px 0 12px}}
.master{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}}
.col{{border:2px solid var(--c);border-radius:8px;overflow:hidden}}
.col .h{{background:var(--c);color:#fff;{LETTER_FONT};font-size:26pt;text-align:center;line-height:1.35}}
.row{{position:relative;display:flex;align-items:center;gap:4px;padding:2px 4px;border-top:1px solid #ddd;height:{row_in}in;box-sizing:border-box}}
.row .ico{{width:{ico_in}in;height:{ico_in}in;flex:0 0 auto}}
.row .t{{flex:1;min-width:0;font-family:'Fira Sans',sans-serif;font-size:{rt}pt;font-weight:500;line-height:1.15}}
.row .t b{{color:var(--c);{LETTER_FONT};font-size:{lb_master}pt;display:block;line-height:1.1}}
.box{{position:absolute;top:5px;right:5px;width:0.16in;height:0.16in;border:1.5px solid #2b2b2b;border-radius:3px;background:#fff}}
.master.cut{{gap:0;border-left:1.2px dashed #999}}
.ccol{{border-right:1.2px dashed #999}}
.ccol .h{{color:var(--c);{LETTER_FONT};font-size:26pt;text-align:center;line-height:1.35;border-bottom:1.2px dashed #999;border-top:1.2px dashed #999}}
.ccard{{border-top:none;border-bottom:1.2px dashed #999;background:color-mix(in srgb, var(--c) 11%, white)}}
.ccard .t b{{font-size:{lb_call}pt;line-height:1.05}}
.chk svg{{display:block;width:100%;height:100%;overflow:visible}}
.h .cn{{font-family:'Fira Sans',sans-serif;font-size:8.5pt;font-weight:500;line-height:1.1;padding-bottom:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
"""
    check = ('<svg viewBox="0 0 20 20"><path d="M3.5 10.5 L8 15 L16.5 4.5" fill="none" stroke="#1E7B3A" '
             'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    cats = cfg.get("_categories") or {}

    def cat(L):   # category name under the letter (categories per column only)
        name = cats.get(L, {}).get("name")
        return f'<div class="cn">{name}</div>' if name else ""

    master = cut = ""
    for L in LETTERS:
        c = lc[L]
        rows = "".join(f'<div class="row">{theme.icon_svg(n, finish, cfg.get("style"))}<div class="t"><b>{L}</b>{n}</div><div class="box"></div></div>' for n in groups[L])
        master += f'<div class="col" style="--c:{c}"><div class="h">{L}{cat(L)}</div>{rows}</div>'
        crow = "".join(f'<div class="row ccard">{theme.icon_svg(n, finish, cfg.get("style"))}<div class="t"><b>{L}</b>{n}</div><div class="box chk">{check}</div></div>' for n in groups[L])
        cut += f'<div class="ccol" style="--c:{c}"><div class="h">{L}{cat(L)}</div>{crow}</div>'
    order = ("in category order" if cfg.get("_categories") else "listed A–Z" if cfg["alpha"] else "in random order")
    free = " The N column has a FREE space on every card." if cfg["free_space"] else ""
    pages = [
        f'''<div class="page"><div class="pad"><h1>Caller's Master Sheet</h1>
<div class="sub">Check off each picture as it's called. Each letter has {k} pictures ({5 * k} total), {order}.{free}</div>
<div class="master">{master}</div></div></div>''',
        f'''<div class="page"><div class="pad"><h1>Calling Cards</h1>
<div class="sub">Cut along the dashed lines and draw from a hat. Each card shows its letter for easy sorting and checking.</div>
<div class="master cut">{cut}</div></div></div>''',
    ]
    return _doc(_skin(css, theme.look()), pages, 'data-nm="10" data-rt="%s"' % rt)
