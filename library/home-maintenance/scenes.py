"""Home Maintenance theme - header scenes.

Each scene returns SVG markup on a 500x188 canvas (the engine wraps it). Pale warm colors, with
the middle third (x 170-330) kept clear for the title.
"""
VB_W, VB_H = 500, 188
LINE = "#CDBFB4"                       # soft warm-gray outline
BRICK, PEACH, SAGE, LSAGE = "#F1C9BC", "#FBE3D8", "#CFE0CA", "#E4EFE1"
SLATE, PALE, GOLD, CREAM = "#D3E0EC", "#EEF3F8", "#F6E3B0", "#FFF9F0"
WOOD, LWOOD, STEEL = "#E8D2BC", "#F3E6D6", "#E1E3EA"


def _r(x, y, w, h, fill, rx=0, sw=1.3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{LINE}" stroke-width="{sw}"/>'


def _p(d, fill="none", sw=1.3):
    return f'<path d="{d}" fill="{fill}" stroke="{LINE}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'


def sky(c1="#F3F7FB", c2="#FFFFFF"):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{VB_W}" height="{VB_H}" fill="url(#sky)"/>')


def ground(y=166, fill=LSAGE):
    return _p(f"M0 {y} Q250 {y - 12} 500 {y} L500 188 L0 188 Z", fill)


def house(x, base, w=110):
    """A small house with a gutter and downspout, its left wall at x."""
    h = w * 0.55
    out = _r(x, base - h, w, h, CREAM)
    out += _p(f"M{x - 10} {base - h + 2} L{x + w / 2} {base - h - w * 0.42} L{x + w + 10} {base - h + 2} Z", BRICK)
    out += _r(x - 12, base - h, w + 24, 6, STEEL, 2)                                  # gutter
    out += _r(x + w + 6, base - h + 6, 5, h - 10, STEEL) + _p(f"M{x + w + 8} {base - 4} L{x + w + 22} {base}", sw=5)
    out += _r(x + w * 0.42, base - h * 0.58, w * 0.18, h * 0.58, SAGE, 2)            # door
    out += _r(x + w * 0.12, base - h * 0.7, w * 0.18, w * 0.16, SLATE) + _r(x + w * 0.7, base - h * 0.7, w * 0.18, w * 0.16, SLATE)
    out += _r(x + w * 0.68, base - h - w * 0.36, 12, 24, BRICK)                       # chimney
    return out


def tree(x, base, h, fill=SAGE):
    return (_r(x - 4, round(base - h * 0.45), 8, round(h * 0.45), WOOD)
            + f'<circle cx="{x}" cy="{round(base - h * 0.65)}" r="{round(h * 0.33)}" fill="{fill}" stroke="{LINE}" stroke-width="1.3"/>')


def fence(x0, x1, base, h=34):
    out = _r(x0, base - h * 0.7, x1 - x0, 5, CREAM) + _r(x0, base - h * 0.3, x1 - x0, 5, CREAM)
    for x in range(x0, x1, 14):
        out += _p(f"M{x} {base} L{x} {base - h + 6} L{x + 5} {base - h} L{x + 10} {base - h + 6} L{x + 10} {base} Z", CREAM)
    return out


def wrench(x, y, ang, s=1.0):
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
            + _p("M-26 -4 L14 -4 L14 4 L-26 4 Z", STEEL)
            + _p("M14 -10 a12 12 0 1 1 0 20 l0 -6 l8 0 l0 -8 l-8 0 Z", STEEL) + '</g>')


def hammer(x, y, ang, s=1.0):
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
            + _r(-4, -10, 8, 48, WOOD, 3) + _p("M-18 -20 L14 -20 L18 -12 L14 -6 L-18 -6 Z", STEEL) + '</g>')


def brush(x, y, ang, s=1.0):
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
            + _r(-4, -6, 8, 30, WOOD, 3) + _r(-10, -16, 20, 10, STEEL, 1) + _p("M-10 -16 L-10 -34 L10 -34 L10 -16 Z", GOLD) + '</g>')


def scene_porch():
    return (sky() + ground() + tree(26, 168, 70, LSAGE) + house(48, 166, 100)
            + _p("M128 186 Q150 178 168 172", sw=6)
            + fence(340, 430, 168) + tree(456, 170, 80) + tree(490, 168, 56, LSAGE)
            + _r(352, 140, 34, 22, SLATE, 3) + _p("M362 140 L362 132 L376 132 L376 140"))


def pegboard(x, w):
    holes = "".join(f'<circle cx="{x + 8 + i * 14}" cy="{20 + j * 14}" r="1.6" fill="{LINE}"/>'
                    for i in range(int((w - 8) // 14)) for j in range(10))
    return _r(x, 8, w, 140, LWOOD, 4) + holes


def scene_workbench():
    left = pegboard(8, 150) + wrench(46, 44, 0) + hammer(112, 36, 0, 0.9) + brush(44, 112, 0, 0.9)
    left += _r(70, 76, 44, 30, PEACH, 4) + _p("M82 76 L82 68 L102 68 L102 76")              # tape-measure box
    right = pegboard(342, 150) + wrench(380, 50, -30) + hammer(450, 34, 10, 0.9) + brush(452, 118, 0, 0.9)
    right += f'<circle cx="390" cy="112" r="20" fill="{SAGE}" stroke="{LINE}" stroke-width="1.3"/>' \
             f'<circle cx="390" cy="112" r="8" fill="{CREAM}" stroke="{LINE}" stroke-width="1.3"/>'
    bench = _r(0, 150, 500, 12, WOOD, 2) + _r(10, 162, 10, 26, WOOD) + _r(480, 162, 10, 26, WOOD)
    return sky("#FBF6EF", "#FFFFFF") + left + right + bench


def drop(x, y, s=1.0):
    return f'<path transform="translate({x},{y}) scale({s})" d="M0 0 Q7 8 5 11 Q0 16 -5 11 Q-7 8 0 0 Z" fill="{SLATE}" stroke="{LINE}" stroke-width="1.1"/>'


def scene_seasons():
    leaves = "".join(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3.4" transform="rotate({a} {x} {y})" fill="{c}" stroke="{LINE}" stroke-width="1"/>'
                     for x, y, a, c in [(30, 40, 20, GOLD), (70, 70, -30, PEACH), (120, 30, 40, BRICK), (150, 90, 10, GOLD),
                                        (100, 110, -20, PEACH)])
    snow = "".join(f'<path d="M{x} {y - 6} L{x} {y + 6} M{x - 5} {y - 3} L{x + 5} {y + 3} M{x - 5} {y + 3} L{x + 5} {y - 3}" '
                   f'stroke="{SLATE}" stroke-width="1.6" stroke-linecap="round"/>'
                   for x, y in [(360, 30), (410, 60), (470, 26), (440, 100), (350, 96)])
    rain = drop(200, 24, 0.6) + drop(300, 30, 0.6) + drop(250, 14, 0.5)
    return (sky("#F6F2EA") + ground(168, LSAGE) + leaves + snow + rain
            + tree(60, 170, 76, GOLD) + tree(120, 172, 58, PEACH)
            + _r(380, 132, 60, 36, CREAM) + _p("M372 134 L410 108 L448 134 Z", BRICK) + _r(404, 146, 12, 22, SAGE, 1)
            + _p("M372 134 L448 134", sw=2.2) + tree(476, 170, 50, LSAGE))


SCENES = {"porch": scene_porch, "workbench": scene_workbench, "seasons": scene_seasons}
