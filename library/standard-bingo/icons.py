"""Standard Bingo theme - the numbers 1-75, drawn four ways.

Every picture is a number. Names are "1" ... "75", so the caller reads them aloud as
"B ... seven" and shows them as numbers. Columns are fixed like real 75-ball bingo
(each preset's "categories" per column in theme.json: B 1-15, I 16-30, N 31-45, G 46-60, O 61-75), and each number is
drawn in its column's color, so a number looks the same at every game size.

Drawing styles (a preset picks one with "style"):
  plain      big bold numeral in the column color, heavy dark outline, dark drop shadow
  ball       glossy bingo ball in the column color with the number on a white center
             (solid fills and strokes only: dashes and transparency make the PDFs many times bigger)
  fireworks  the plain numeral filled with a night sky of fireworks; shadow in the column color
  seasons    the plain numeral filled with four season bands; shadow in the column color

Numbers are drawn as shapes from digits.py (no fonts needed), on the usual 100x100 canvas.
The engine adds the shared outline; the number shapes set their own strokes.
"""
import importlib.util
import math
import os

_spec = importlib.util.spec_from_file_location("standard_bingo_digits",
                                               os.path.join(os.path.dirname(os.path.abspath(__file__)), "digits.py"))
_digits = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_digits)
GLYPHS, HEIGHT = _digits.GLYPHS, _digits.HEIGHT

# column colors (theme.json drawing.palette): (fill, dark). look.letter_colors uses a darker I
# orange (#E8890C) so the I letter text stays readable on white.
COL = {"B": ("#D63A3A", "#9E2323"), "I": ("#F29A1F", "#C26E0C"), "N": ("#3E9A4A", "#276B31"),
       "G": ("#2F78C4", "#1D5290"), "O": ("#8A4FB8", "#5F3285")}
INK, W, GOLD = "#2B2B2B", "#FFFFFF", "#FFCF3F"


def column(n):
    return "BINGO"[(n - 1) // 15]


def number_path(text, font, cx, cy, h, maxw, gap=0.04):
    """SVG path for `text` centred on (cx, cy): digit height h, squeezed sideways to fit maxw."""
    g = GLYPHS[font]
    adv = [g[ch][0] for ch in text]
    total = sum(adv) + gap * adv[0] * (len(text) - 1)
    top = HEIGHT[font]
    s = h / top
    sx = min(s, maxw / total)
    ox, oy = cx - total * sx / 2, cy + h / 2
    parts, x = [], 0.0
    for ch, a in zip(text, adv):
        for op, pts in g[ch][1]:
            xy = " ".join(f"{ox + (x + pts[i]) * sx:.2f} {oy - pts[i + 1] * s:.2f}" for i in range(0, len(pts), 2))
            parts.append(op + xy)
        x += a + gap * adv[0]
    return "".join(parts)


# ------------------------------------------------------------------ plain
def plain(n):
    c, d = COL[column(n)]
    g = number_path(str(n), "fira", 49, 49, 62, 84)
    return (f'<path d="{g}" fill="{INK}" stroke="{INK}" stroke-width="7" transform="translate(2.5 3)"/>'
            f'<path d="{g}" fill="{c}" stroke="{INK}" stroke-width="3.2"/>')


# ------------------------------------------------------------------ ball
def tint(hex_color, amount):
    """Mix a color toward white (solid, so PDFs stay small: no transparency)."""
    rgb = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(v + (255 - v) * amount):02X}" for v in rgb)


def ball(n):
    c, d = COL[column(n)]
    hi = tint(c, 0.85)
    g = number_path(str(n), "archivo", 50, 51, 27, 40)
    return f'''<circle cx="50" cy="50" r="46" fill="{c}"/>
<path d="M12 64 A40 40 0 0 0 88 64 A46 46 0 0 1 12 64 Z" fill="{d}" stroke="none"/>
<circle cx="50" cy="51" r="30" fill="{W}"/>
<circle cx="50" cy="51" r="25.5" fill="none" stroke="{tint(c, 0.35)}" stroke-width="1.6"/>
<path d="{g}" fill="{INK}" stroke="none"/>
<path d="M20 34 Q27 17 46 11" fill="none" stroke="{hi}" stroke-width="4.5"/>
<circle cx="15.5" cy="45" r="2.4" fill="{hi}" stroke="none"/>'''


# ------------------------------------------------------------------ filled numerals
def snowflake(x, y, r, col=W):
    arms = "".join(f"M{x} {y} L{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f} "
                   for a in [k * math.pi / 3 for k in range(6)])
    return f'<path d="{arms}" stroke="{col}" stroke-width="1.6" fill="none"/>'


def fill_fireworks():
    s = '<rect width="100" height="100" fill="#1A2152"/>'
    for cx, cy, R, col in [(26, 26, 18, "#FFCF3F"), (72, 30, 20, "#FF5FA2"), (40, 72, 17, "#55E0E8"), (80, 78, 15, "#9BEA5C")]:
        for k in range(12):
            a = 2 * math.pi * k / 12
            s += (f'<path d="M{cx + R * .35 * math.cos(a):.1f} {cy + R * .35 * math.sin(a):.1f} '
                  f'L{cx + R * math.cos(a):.1f} {cy + R * math.sin(a):.1f}" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>')
            s += f'<circle cx="{cx + R * 1.15 * math.cos(a):.1f}" cy="{cy + R * 1.15 * math.sin(a):.1f}" r="1.2" fill="{col}"/>'
    for x, y in [(52, 8), (8, 52), (60, 52), (92, 50), (14, 92)]:
        s += f'<circle cx="{x}" cy="{y}" r="1" fill="{W}"/>'
    return s


def fill_seasons():
    s = ('<rect x="0" width="25" height="100" fill="#BDE7A6"/><rect x="25" width="25" height="100" fill="#FFE07A"/>'
         '<rect x="50" width="25" height="100" fill="#F5A25A"/><rect x="75" width="25" height="100" fill="#CDE8F7"/>')
    for x, y in [(8, 20), (17, 48), (7, 74), (16, 92)]:                     # spring blossoms
        s += "".join(f'<circle cx="{x + 3 * math.cos(a):.1f}" cy="{y + 3 * math.sin(a):.1f}" r="2.2" fill="#FF8FB8"/>'
                     for a in [k * 2 * math.pi / 5 for k in range(5)])
        s += f'<circle cx="{x}" cy="{y}" r="1.4" fill="#FFF3A0"/>'
    for x, y in [(37, 22), (36, 64)]:                                       # summer suns
        s += f'<circle cx="{x}" cy="{y}" r="5" fill="#FF9F1C"/>' + "".join(
            f'<path d="M{x + 7 * math.cos(a):.1f} {y + 7 * math.sin(a):.1f} L{x + 10 * math.cos(a):.1f} {y + 10 * math.sin(a):.1f}" '
            f'stroke="#FF9F1C" stroke-width="1.8" stroke-linecap="round"/>' for a in [k * math.pi / 4 for k in range(8)])
    for x, y, a in [(58, 18, 20), (68, 44, -30), (57, 70, 60), (68, 90, 0)]:   # autumn leaves
        s += f'<path d="M{x} {y - 5} Q{x + 6} {y} {x} {y + 5} Q{x - 6} {y} {x} {y - 5} Z" fill="#B5361C" transform="rotate({a} {x} {y})"/>'
    for x, y in [(88, 16), (82, 42), (91, 64), (83, 88)]:                   # winter snowflakes
        s += snowflake(x, y, 4)
    return s


def filled(n, style, scene):
    c, d = COL[column(n)]
    g = number_path(str(n), "fira", 49, 49, 66, 86)
    cid = f"sb-{style}-{n}"          # clip ids are unique per style and number
    return (f'<defs><clipPath id="{cid}"><path d="{g}"/></clipPath></defs>'
            f'<path d="{g}" fill="{d}" stroke="{d}" stroke-width="7" transform="translate(2.5 3)"/>'
            f'<g clip-path="url(#{cid})" stroke="none">{scene()}</g>'
            f'<path d="{g}" fill="none" stroke="{INK}" stroke-width="3.4"/>')


NUMBERS = range(1, 76)
STYLES = {
    "plain": {str(n): plain(n) for n in NUMBERS},
    "ball": {str(n): ball(n) for n in NUMBERS},
    "fireworks": {str(n): filled(n, "fireworks", fill_fireworks) for n in NUMBERS},
    "seasons": {str(n): filled(n, "seasons", fill_seasons) for n in NUMBERS},
}
ICONS = STYLES["plain"]      # the default drawing (also used for library/standard-bingo/svg/)
