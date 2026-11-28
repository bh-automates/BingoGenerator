"""Thanksgiving theme - icon library.

Drawing style (see theme.json "drawing"): flat cartoon clip-art, bold simple
shapes, warm autumn palette, one shared dark rounded outline added by
engine.svgkit.wrap_icon(). Every icon is inner SVG markup on a 100x100 canvas,
drawn back to front, using only the palette constants below.

To add an icon: I["Name"] = f'''...shapes...'''  then list "Name" in a preset
in theme.json. Keep it readable at 0.6 inch.
"""
import math
from engine.svgkit import star_pts  # noqa: F401

OR, DOR, RED, CRAN, GOLD, STRAW = "#EE8A2A", "#C9621B", "#C8352B", "#9E1B32", "#F2B632", "#EBC660"
CREAM, SKIN, BR, LBR, DBR = "#FBF0D6", "#F6CBA5", "#9A5B2C", "#D19A5E", "#6B3B1A"
G, DG, BLUE, LBLUE, GRAY, W, INK = "#5E8B3A", "#3F6427", "#3F7FC1", "#D9ECF8", "#A9ABB8", "#FFFFFF", "#2B2B2B"
TAN, ROAST, GRAVY, BUTTER = "#E9B872", "#C8782E", "#7A4A22", "#FBE27A"

_MAPLE = ("M50 80 L46 67 L27 73 L31 62 L13 52 L21 48 L15 33 L30 36 L32 27 L44 40 L40 17 "
          "L46 20 L50 7 L54 20 L60 17 L56 40 L68 27 L70 36 L85 33 L79 48 L87 52 L69 62 L73 73 L54 67 Z")


def maple(x, y, s=1.0, ang=0, fill=OR, sw=None):
    """Maple leaf centred on (x, y); s=1 fills the whole canvas."""
    w = f' stroke-width="{sw}"' if sw else ""
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s}) translate(-50,-50)">'
            f'<path d="M50 78 L50 94" fill="none" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="{_MAPLE}" fill="{fill}"{w}/></g>')


def thick(d, fill, w=5, ow=9):
    """Thick line: dark outline pass, then the colour on top."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{ow}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def hilite(d, w=3.5):
    return f'<path d="{d}" fill="none" stroke="{W}" stroke-width="{w}" stroke-linecap="round"/>'


def eye(x, y, r=2.6):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}" stroke="none"/>'


I = {}

# ---------------------------------------------------------------- feast
I["Pumpkin"] = f'''
<ellipse cx="29" cy="62" rx="20" ry="27" fill="{DOR}"/>
<ellipse cx="71" cy="62" rx="20" ry="27" fill="{DOR}"/>
<ellipse cx="40" cy="62" rx="19" ry="30" fill="{OR}"/>
<ellipse cx="60" cy="62" rx="19" ry="30" fill="{OR}"/>
<ellipse cx="50" cy="62" rx="12" ry="31" fill="{OR}"/>
<path d="M45 34 Q43 22 49 13 L56 15 Q51 24 54 34 Z" fill="{DBR}"/>
<path d="M55 22 Q70 8 84 16 Q73 30 55 22 Z" fill="{G}"/>
<path d="M58 21 Q68 17 76 17" fill="none" stroke-width="1.5"/>
{hilite("M33 46 Q30 58 33 70")}
'''

I["Pumpkin Pie"] = f'''
<path d="M10 66 L88 62 L88 80 L10 80 Z" fill="{LBR}"/>
<path d="M10 66 L88 62 L88 73 L10 74 Z" fill="{DOR}"/>
<path d="M10 66 L78 34 Q94 46 88 62 Z" fill="{OR}"/>
<path d="M76 30 Q98 44 90 66 L84 64 Q90 48 74 38 Z" fill="{LBR}"/>
<path d="M88 62 L94 62 L94 80 L88 80 Z" fill="{LBR}"/>
<path d="M36 56 Q32 46 42 44 Q42 34 52 36 Q56 28 62 34 Q70 34 68 44 Q76 48 70 56 Z" fill="{W}"/>
<path d="M54 36 Q58 26 62 34" fill="{W}"/>
{hilite("M24 63 L46 53", 3)}
'''

I["Apple"] = f'''
{thick("M50 32 Q48 20 53 10", BR, 5, 9)}
<path d="M50 30 Q34 18 20 30 Q8 46 16 68 Q26 92 42 90 Q50 88 50 88 Q50 88 58 90 Q74 92 84 68 Q92 46 80 30 Q66 18 50 30 Z" fill="{RED}"/>
<path d="M53 20 Q64 5 80 11 Q71 26 53 20 Z" fill="{G}"/>
{hilite("M27 42 Q23 54 28 64", 4)}
'''

I["Apple Cider"] = f'''
<path d="M38 22 q-6 -7 0 -13 M50 24 q-6 -8 0 -16 M62 22 q-6 -7 0 -13" fill="none" stroke="{GRAY}" stroke-width="3" stroke-linecap="round"/>
{thick("M72 46 Q92 46 90 62 Q88 78 70 76", CREAM, 6, 12)}
<path d="M22 34 L78 34 L74 86 Q73 93 65 93 L35 93 Q27 93 26 86 Z" fill="{CREAM}"/>
<ellipse cx="50" cy="35" rx="28" ry="6.5" fill="{DOR}"/>
<rect x="60" y="10" width="7" height="32" rx="3" fill="{BR}" transform="rotate(18 63 26)"/>
<circle cx="50" cy="66" r="11" fill="{RED}"/>
<path d="M51 55 Q57 47 64 50 Q60 57 51 55 Z" fill="{G}"/>
<path d="M50 56 L50 53" stroke-width="2"/>
{hilite("M31 46 L33 80")}
'''

I["Butternut Squash"] = f'''
<rect x="45" y="6" width="9" height="14" rx="3" fill="{DBR}"/>
<path d="M43 18 Q56 14 58 26 Q60 42 68 54 Q86 70 76 86 Q64 98 44 93 Q22 87 26 67 Q30 52 36 42 Q38 22 43 18 Z" fill="{TAN}"/>
<path d="M30 70 Q34 60 50 62 Q68 64 76 74" fill="none" stroke="{DOR}" stroke-width="2"/>
{hilite("M42 26 Q40 38 37 46")}
{hilite("M34 72 Q34 82 42 86")}
'''

_kern = []
for _i, _y in enumerate(range(18, 82, 7)):
    _hw = 13 * math.sqrt(max(0.0, 1 - ((_y - 48) / 38) ** 2))
    for _f in (-0.62, 0, 0.62):
        _kern.append(f'<circle cx="{50 + _f * _hw:.1f}" cy="{_y}" r="3.3" fill="{GOLD}" stroke-width="1"/>')
I["Corn"] = f'''
<path d="M50 94 Q18 72 24 28 Q34 60 50 70 Z" fill="{G}"/>
<ellipse cx="50" cy="48" rx="16" ry="38" fill="{STRAW}"/>
{"".join(_kern)}
<path d="M50 95 Q78 74 76 32 Q66 62 50 72 Z" fill="{G}"/>
<path d="M50 95 Q28 82 32 52 Q40 74 54 80 Z" fill="{DG}"/>
'''

I["Cornucopia"] = f'''
<path d="M30 40 Q62 38 80 26 Q94 16 92 6 Q100 28 84 46 Q66 70 30 88 Z" fill="{LBR}"/>
<path d="M44 42 Q50 62 46 82 M60 38 Q66 54 62 70 M74 30 Q80 42 76 54" fill="none" stroke="{BR}" stroke-width="2"/>
<ellipse cx="30" cy="64" rx="13" ry="24" fill="{DBR}"/>
<g fill="#7B3F8F"><circle cx="14" cy="58" r="5"/><circle cx="22" cy="56" r="5"/><circle cx="18" cy="65" r="5"/><circle cx="10" cy="66" r="5"/><circle cx="15" cy="73" r="5"/></g>
<ellipse cx="22" cy="84" rx="13" ry="10" fill="{OR}"/>
<path d="M22 74 L22 70" stroke-width="3"/>
<circle cx="44" cy="88" r="9" fill="{RED}"/>
<path d="M30 46 Q38 36 46 42 Q38 50 30 46 Z" fill="{G}"/>
<ellipse cx="8" cy="86" rx="5" ry="8" fill="{GOLD}" transform="rotate(-30 8 86)"/>
'''

I["Cranberry Sauce"] = f'''
<ellipse cx="50" cy="80" rx="44" ry="13" fill="{W}"/>
<ellipse cx="50" cy="79" rx="32" ry="8" fill="#EFEAE0"/>
<path d="M30 34 L30 76 Q50 84 70 76 L70 34 Z" fill="{CRAN}"/>
<ellipse cx="50" cy="34" rx="20" ry="6" fill="{RED}"/>
<path d="M30 49 Q50 55 70 49 M30 63 Q50 69 70 63" fill="none" stroke="#6E1022" stroke-width="1.8"/>
{hilite("M36 42 L36 70", 3)}
<circle cx="80" cy="74" r="5" fill="{RED}"/><circle cx="20" cy="75" r="5" fill="{RED}"/><circle cx="86" cy="80" r="4.5" fill="{CRAN}"/>
'''

I["Dinner Roll"] = f'''
<ellipse cx="50" cy="82" rx="42" ry="8" fill="#EFE3CC"/>
<path d="M14 72 Q8 44 32 40 Q38 24 52 28 Q66 22 74 38 Q94 42 88 70 Q86 82 50 82 Q16 82 14 72 Z" fill="#D8994A"/>
<path d="M34 42 Q44 58 40 80 M66 40 Q58 58 62 80" fill="none" stroke="{BR}" stroke-width="2.2"/>
<path d="M40 34 Q52 30 62 36" fill="none" stroke="#F2C98A" stroke-width="4" stroke-linecap="round"/>
{hilite("M20 58 Q22 48 30 46", 3)}
'''

I["Gravy Boat"] = f'''
<ellipse cx="52" cy="85" rx="42" ry="9" fill="{W}"/>
{thick("M78 50 Q97 46 93 62 Q89 72 76 68", CREAM, 5, 11)}
<rect x="40" y="74" width="24" height="9" rx="2" fill="{CREAM}"/>
<path d="M6 38 Q20 46 30 48 L82 48 Q82 72 62 78 L42 78 Q28 74 22 60 Q16 48 6 38 Z" fill="{CREAM}"/>
<path d="M8 39 Q20 43 30 44 L82 44 Q82 38 72 38 L30 38 Q18 37 8 39 Z" fill="{GRAVY}"/>
<path d="M8 40 Q5 50 8 57 Q11 61 13 56 Q13 49 11 42 Z" fill="{GRAVY}"/>
<path d="M30 58 Q50 62 76 56" fill="none" stroke="{OR}" stroke-width="3"/>
{hilite("M34 52 Q36 64 44 70", 3)}
'''

I["Mashed Potatoes"] = f'''
<path d="M22 56 Q18 40 32 38 Q34 24 50 26 Q64 22 68 36 Q84 36 78 56 Z" fill="{CREAM}"/>
<path d="M32 46 Q42 40 52 46 Q60 50 68 44 M38 36 Q46 32 54 36" fill="none" stroke-width="1.6"/>
<path d="M42 30 L56 25 L62 31 L48 36 Z" fill="{BUTTER}"/>
<path d="M48 36 L62 31 L62 34 L48 39 Z" fill="{GOLD}"/>
<path d="M10 52 L90 52 Q88 84 60 89 L40 89 Q12 84 10 52 Z" fill="{BLUE}"/>
<path d="M14 62 Q50 70 86 62" fill="none" stroke="{W}" stroke-width="3"/>
{hilite("M20 58 Q24 74 34 82", 3)}
'''

I["Wishbone"] = f'''
{thick("M24 86 Q28 50 50 24 Q72 50 76 86", "#F3E2BE", 9, 14)}
<ellipse cx="50" cy="22" rx="9" ry="7" fill="#F3E2BE"/>
<circle cx="23" cy="88" r="6.5" fill="#F3E2BE"/><circle cx="77" cy="88" r="6.5" fill="#F3E2BE"/>
{hilite("M33 62 Q38 44 48 32", 2.5)}
<g fill="{GOLD}" stroke="none"><circle cx="16" cy="26" r="3"/><circle cx="84" cy="30" r="3"/><circle cx="86" cy="56" r="2.2"/><circle cx="14" cy="54" r="2.2"/></g>
'''


def _drum(x, y, ang):
    return (f'<g transform="translate({x},{y}) rotate({ang})"><rect x="14" y="-3.5" width="12" height="7" fill="#F3E2BE"/>'
            f'<circle cx="27" cy="-4" r="4" fill="#F3E2BE"/><circle cx="27" cy="4" r="4" fill="#F3E2BE"/>'
            f'<ellipse cx="4" cy="0" rx="14" ry="10" fill="{ROAST}"/></g>')


I["Turkey Dinner"] = f'''
<ellipse cx="50" cy="78" rx="47" ry="15" fill="{W}"/>
<ellipse cx="50" cy="76" rx="37" ry="10" fill="#EEF1F4"/>
<path d="M8 76 Q14 66 22 72 Q16 80 8 76 Z M92 76 Q86 66 78 72 Q84 80 92 76 Z" fill="{G}"/>
<circle cx="16" cy="82" r="3.5" fill="{RED}"/><circle cx="84" cy="82" r="3.5" fill="{RED}"/>
<path d="M16 66 Q14 38 48 34 Q82 34 86 60 Q88 76 50 78 Q18 78 16 66 Z" fill="{ROAST}"/>
{_drum(30, 46, -150)}{_drum(70, 46, -30)}
<path d="M30 70 Q50 76 72 70" fill="none" stroke="{BR}" stroke-width="2"/>
{hilite("M38 42 Q50 38 60 42", 3.5)}
'''

_cubes = "".join(
    f'<rect x="{x - 6}" y="{y - 6}" width="12" height="11" rx="2" fill="{c}" transform="rotate({a} {x} {y})"/>'
    for x, y, a, c in [(28, 50, 15, "#C98A4B"), (42, 46, -10, "#E0A964"), (58, 45, 20, "#C98A4B"), (72, 50, -15, "#E0A964"),
                       (36, 36, -25, "#E0A964"), (50, 33, 8, "#C98A4B"), (64, 36, 30, "#E0A964"), (50, 22, -12, "#E0A964")])
I["Stuffing"] = f'''
<path d="M18 56 Q20 30 50 24 Q80 30 82 56 Z" fill="#A8693A"/>
{_cubes}
<g fill="{G}" stroke="none"><circle cx="34" cy="44" r="2.2"/><circle cx="56" cy="40" r="2.2"/><circle cx="46" cy="28" r="2"/><circle cx="68" cy="44" r="2.2"/><circle cx="44" cy="52" r="2"/></g>
<rect x="22" y="40" width="9" height="5" rx="2" fill="#B9D57A" transform="rotate(-20 26 42)"/>
<path d="M10 52 L90 52 Q88 84 60 89 L40 89 Q12 84 10 52 Z" fill="{W}"/>
<path d="M13 61 Q50 69 87 61" fill="none" stroke="{RED}" stroke-width="4"/>
<path d="M18 74 Q50 82 82 74" fill="none" stroke="{RED}" stroke-width="2"/>
'''

I["Green Beans"] = f'''
<rect x="4" y="48" width="12" height="9" rx="4" fill="{DOR}"/><rect x="84" y="48" width="12" height="9" rx="4" fill="{DOR}"/>
<rect x="12" y="32" width="76" height="22" rx="9" fill="{DG}"/>
{thick("M20 44 Q28 28 40 30", "#7FB24A", 5, 9)}{thick("M44 44 Q50 26 62 28", "#7FB24A", 5, 9)}{thick("M64 44 Q74 30 82 36", "#7FB24A", 5, 9)}
<g fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"><path d="M28 40 q4 -5 8 0"/><path d="M52 36 q4 -5 8 0"/><path d="M38 46 q4 -4 8 0"/><path d="M68 42 q4 -5 8 0"/><path d="M58 46 q3 -4 7 0"/></g>
<path d="M10 46 L90 46 L84 80 Q82 87 75 87 L25 87 Q18 87 16 80 Z" fill="{DOR}"/>
<path d="M14 56 L86 56" stroke="{CREAM}" stroke-width="3"/>
{hilite("M22 62 L26 80", 3)}
'''

I["Place Setting"] = f'''
<circle cx="51" cy="52" r="29" fill="{W}"/>
<circle cx="51" cy="52" r="24" fill="none" stroke="{OR}" stroke-width="2.5"/>
<circle cx="51" cy="52" r="19" fill="#F3EEE4"/>
{maple(51, 52, 0.3, -10, RED, 6)}
<rect x="12" y="44" width="7" height="44" rx="3.5" fill="{GRAY}"/>
<path d="M9 14 L9 34 Q9 44 15.5 44 Q22 44 22 34 L22 14 L19.5 14 L19.5 32 L17 32 L17 14 L14 14 L14 32 L11.5 32 L11.5 14 Z" fill="{GRAY}"/>
<path d="M84 12 Q95 30 91 50 L84 50 Z" fill="{GRAY}"/>
<rect x="82.5" y="49" width="9" height="40" rx="3.5" fill="{BR}"/>
'''

I["Rolling Pin"] = f'''
<ellipse cx="50" cy="76" rx="44" ry="15" fill="{CREAM}"/>
<g fill="{W}" stroke="none"><circle cx="20" cy="74" r="2"/><circle cx="78" cy="80" r="2"/><circle cx="66" cy="70" r="1.6"/><circle cx="32" cy="84" r="1.6"/></g>
<g transform="rotate(-12 50 50)">
<rect x="4" y="44" width="20" height="11" rx="5.5" fill="{BR}"/><rect x="76" y="44" width="20" height="11" rx="5.5" fill="{BR}"/>
<rect x="20" y="36" width="60" height="27" rx="8" fill="{LBR}"/>
<path d="M30 52 Q42 50 54 54 M48 44 Q60 42 70 46" fill="none" stroke="{BR}" stroke-width="1.6"/>
{hilite("M26 42 L74 42", 3.5)}
</g>
'''

# ---------------------------------------------------------------- nature
I["Acorn"] = f'''
{thick("M50 24 Q50 12 59 8", BR, 4.5, 8.5)}
<path d="M24 46 Q22 78 50 93 Q78 78 76 46 Z" fill="{LBR}"/>
<path d="M18 48 Q16 26 50 22 Q84 26 82 48 Q50 57 18 48 Z" fill="{BR}"/>
<path d="M28 34 L40 46 M40 27 L56 44 M56 25 L70 41 M30 44 L44 29 M46 47 L62 27 M62 47 L76 34" fill="none" stroke="{DBR}" stroke-width="1.5"/>
{hilite("M32 58 Q34 72 44 80", 4)}
'''

_straw = "".join(f'<path d="M{x} {y} l{d} 6" fill="none" stroke="#B48A2E" stroke-width="1.5" stroke-linecap="round"/>'
                 for x, y, d in [(16, 52, 2), (34, 66, -2), (42, 52, 2), (58, 70, 2), (18, 72, -1), (60, 54, -2), (36, 76, 1)])
I["Hay Bale"] = f'''
<path d="M10 46 L30 26 L90 26 L68 46 Z" fill="#F4DC8C"/>
<path d="M68 46 L90 26 L90 66 L68 86 Z" fill="#C9A23E"/>
<rect x="10" y="46" width="58" height="40" rx="3" fill="{STRAW}"/>
{_straw}
<path d="M27 46 L27 86 M51 46 L51 86 M27 46 L47 26 M51 46 L71 26" fill="none" stroke="{RED}" stroke-width="3.5"/>
<path d="M30 32 l8 0 M60 32 l10 0 M76 46 l6 -2 M78 62 l5 -3" fill="none" stroke="#B48A2E" stroke-width="1.5" stroke-linecap="round"/>
<path d="M4 90 Q50 84 96 90" fill="none" stroke="{G}" stroke-width="4" stroke-linecap="round"/>
'''

I["Leaf Pile"] = f'''
<path d="M4 90 Q12 52 50 46 Q88 52 96 90 Z" fill="{DOR}"/>
{maple(22, 78, 0.36, -30, GOLD, 6)}{maple(76, 78, 0.36, 25, RED, 6)}{maple(48, 80, 0.36, 5, OR, 6)}
{maple(34, 62, 0.34, 20, RED, 6)}{maple(62, 60, 0.34, -15, GOLD, 6)}{maple(48, 50, 0.32, -5, OR, 6)}
{maple(20, 22, 0.26, 35, OR, 7)}{maple(80, 18, 0.24, -30, GOLD, 7)}{maple(54, 16, 0.2, 15, RED, 8)}
'''

I["Maple Leaf"] = f'''
{maple(50, 48, 1.0, 0, OR)}
<path d="M50 74 L50 22 M50 60 L24 46 M50 60 L76 46 M50 46 L36 30 M50 46 L64 30" fill="none" stroke="{DOR}" stroke-width="2"/>
'''

_pet = "".join(f'<ellipse cx="50" cy="16" rx="7" ry="13" fill="{GOLD}" transform="rotate({a} 50 37)"/>' for a in range(0, 360, 30))
_pet2 = "".join(f'<ellipse cx="50" cy="19" rx="5.5" ry="11" fill="#F7CB4D" transform="rotate({a} 50 37)"/>' for a in range(15, 360, 30))
_seed = "".join(f'<circle cx="{50 + r * math.cos(t):.1f}" cy="{37 + r * math.sin(t):.1f}" r="1.5" fill="{BR}" stroke="none"/>'
                for r, n in [(5, 6), (10, 10)] for t in [i * 2 * math.pi / n for i in range(n)])
I["Sunflower"] = f'''
{thick("M50 60 Q47 80 50 97", G, 5, 9)}
<path d="M50 82 Q30 66 18 74 Q30 90 50 82 Z" fill="{G}"/>
<path d="M50 74 Q70 58 84 66 Q72 82 50 74 Z" fill="{G}"/>
{_pet}{_pet2}
<circle cx="50" cy="37" r="15" fill="{DBR}"/>
{_seed}
'''


def _grains(x0, y0, x1, y1):
    out = []
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90
    for t in (0.56, 0.68, 0.8, 0.92):
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        out.append(f'<ellipse cx="{cx - 4:.1f}" cy="{cy:.1f}" rx="3.6" ry="6.5" fill="{STRAW}" stroke-width="1.6" transform="rotate({ang - 28:.0f} {cx - 4:.1f} {cy:.1f})"/>')
        out.append(f'<ellipse cx="{cx + 4:.1f}" cy="{cy:.1f}" rx="3.6" ry="6.5" fill="{STRAW}" stroke-width="1.6" transform="rotate({ang + 28:.0f} {cx + 4:.1f} {cy:.1f})"/>')
    out.append(f'<ellipse cx="{x1:.1f}" cy="{y1 - 3:.1f}" rx="3.4" ry="6.5" fill="{STRAW}" stroke-width="1.6" transform="rotate({ang:.0f} {x1:.1f} {y1 - 3:.1f})"/>')
    return "".join(out)


I["Wheat"] = f'''
{thick("M50 96 L26 14", "#D9B24C", 3, 6.5)}{thick("M50 96 L50 8", "#D9B24C", 3, 6.5)}{thick("M50 96 L74 14", "#D9B24C", 3, 6.5)}
{_grains(50, 96, 26, 14)}{_grains(50, 96, 50, 8)}{_grains(50, 96, 74, 14)}
<rect x="38" y="66" width="24" height="8" rx="3" fill="{RED}"/>
<path d="M50 74 Q42 86 36 88 M50 74 Q58 86 64 88" fill="none" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>
'''

# ---------------------------------------------------------------- animals
_tail = "".join(f'<ellipse cx="50" cy="30" rx="9.5" ry="21" fill="{c}" transform="rotate({a} 50 60)"/>'
                for a, c in zip(range(-66, 67, 22), [RED, OR, GOLD, DOR, GOLD, OR, RED]))
I["Turkey"] = f'''
{_tail}
<ellipse cx="50" cy="64" rx="23" ry="23" fill="{BR}"/>
<ellipse cx="50" cy="70" rx="13" ry="14" fill="{LBR}"/>
<path d="M30 58 Q22 70 32 80 Q36 68 36 60 Z M70 58 Q78 70 68 80 Q64 68 64 60 Z" fill="{DBR}"/>
<ellipse cx="50" cy="42" rx="11" ry="13" fill="{BR}"/>
<circle cx="45" cy="39" r="4" fill="{W}"/><circle cx="55" cy="39" r="4" fill="{W}"/>
{eye(45.5, 39.5, 2)}{eye(54.5, 39.5, 2)}
<path d="M46 45 L54 45 L50 52 Z" fill="{GOLD}" stroke-width="1.6"/>
<path d="M53 47 Q60 52 56 62 Q51 58 52 49 Z" fill="{RED}"/>
<path d="M42 86 L42 95 M58 86 L58 95 M38 96 L42 93 L46 96 M54 96 L58 93 L62 96" fill="none" stroke="{OR}" stroke-width="3" stroke-linecap="round"/>
'''

SQ = "#B5652E"
I["Squirrel"] = f'''
<path d="M56 88 Q88 88 92 60 Q96 28 76 16 Q58 8 52 24 Q66 22 70 36 Q74 54 58 68 Z" fill="{SQ}"/>
<path d="M62 74 Q82 70 84 50 Q86 32 74 24" fill="none" stroke="#D9894E" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="44" cy="70" rx="18" ry="21" fill="{SQ}"/>
<ellipse cx="41" cy="72" rx="10" ry="14" fill="{CREAM}"/>
<path d="M36 30 L40 14 L48 28 Z" fill="{SQ}"/>
<path d="M22 44 Q20 28 38 27 Q52 28 52 42 Q50 54 38 54 Q30 54 22 44 Z" fill="{SQ}"/>
{eye(35, 38, 2.8)}<circle cx="34" cy="37" r="0.9" fill="{W}" stroke="none"/>
<circle cx="22" cy="44" r="2.4" fill="{INK}" stroke="none"/>
<ellipse cx="34" cy="64" rx="7" ry="8" fill="{LBR}"/>
<path d="M27 60 Q34 54 41 60 Q34 64 27 60 Z" fill="{BR}"/>
<ellipse cx="34" cy="90" rx="8" ry="4" fill="{SQ}"/><ellipse cx="52" cy="90" rx="8" ry="4" fill="{SQ}"/>
'''

I["Owl"] = f'''
<path d="M8 90 Q50 82 92 88" fill="none" stroke="{DBR}" stroke-width="6" stroke-linecap="round"/>
{maple(84, 80, 0.26, 30, RED, 7)}
<path d="M28 30 L22 10 L40 22 Z M72 30 L78 10 L60 22 Z" fill="{DOR}"/>
<ellipse cx="50" cy="54" rx="28" ry="32" fill="{DOR}"/>
<ellipse cx="50" cy="64" rx="17" ry="20" fill="{CREAM}"/>
<path d="M42 58 l4 4 l4 -4 l4 4 l4 -4 M42 68 l4 4 l4 -4 l4 4 l4 -4" fill="none" stroke="{LBR}" stroke-width="1.8"/>
<path d="M22 50 Q12 66 24 80 Q28 64 28 50 Z M78 50 Q88 66 76 80 Q72 64 72 50 Z" fill="{BR}"/>
<circle cx="39" cy="38" r="10" fill="{W}"/><circle cx="61" cy="38" r="10" fill="{W}"/>
{eye(40, 39, 4.5)}{eye(60, 39, 4.5)}
<path d="M46 46 L54 46 L50 54 Z" fill="{GOLD}" stroke-width="1.6"/>
<path d="M40 86 l0 -6 M46 86 l0 -6 M54 86 l0 -6 M60 86 l0 -6" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
'''

I["Fox"] = f'''
<path d="M62 90 Q94 92 94 66 Q94 50 82 48 Q88 66 70 78 Z" fill="{OR}"/>
<path d="M82 48 Q94 50 94 64 Q88 56 80 52 Z" fill="{W}"/>
<path d="M30 92 Q26 62 50 56 Q74 62 70 92 Z" fill="{OR}"/>
<path d="M41 92 Q42 66 50 62 Q58 66 59 92 Z" fill="{W}"/>
<rect x="34" y="84" width="10" height="9" rx="3" fill="{DBR}"/><rect x="56" y="84" width="10" height="9" rx="3" fill="{DBR}"/>
<path d="M20 12 L38 32 Q50 26 62 32 L80 12 L78 42 Q72 60 50 66 Q28 60 22 42 Z" fill="{OR}"/>
<path d="M25 20 L35 33 L27 38 Z M75 20 L65 33 L73 38 Z" fill="{DBR}"/>
<path d="M24 44 Q36 46 44 54 Q50 60 50 66 Q30 60 24 44 Z M76 44 Q64 46 56 54 Q50 60 50 66 Q70 60 76 44 Z" fill="{W}"/>
{eye(39, 44, 3)}{eye(61, 44, 3)}
<ellipse cx="50" cy="63" rx="4" ry="3" fill="{INK}"/>
'''

I["Deer"] = f'''
{thick("M38 26 Q30 14 32 4 M34 16 Q24 14 20 6 M36 21 Q26 22 18 18", LBR, 3.5, 7.5)}
{thick("M62 26 Q70 14 68 4 M66 16 Q76 14 80 6 M64 21 Q74 22 82 18", LBR, 3.5, 7.5)}
<path d="M40 80 Q38 94 32 98 L68 98 Q62 94 60 80 Z" fill="{BR}"/>
<path d="M44 86 Q50 96 56 86 L58 98 L42 98 Z" fill="{CREAM}"/>
<ellipse cx="26" cy="38" rx="13" ry="6.5" fill="{BR}" transform="rotate(-25 26 38)"/>
<ellipse cx="74" cy="38" rx="13" ry="6.5" fill="{BR}" transform="rotate(25 74 38)"/>
<ellipse cx="27" cy="38" rx="7" ry="3" fill="{LBR}" stroke="none" transform="rotate(-25 27 38)"/>
<ellipse cx="73" cy="38" rx="7" ry="3" fill="{LBR}" stroke="none" transform="rotate(25 73 38)"/>
<path d="M36 30 Q50 22 64 30 Q70 48 60 72 Q56 84 50 84 Q44 84 40 72 Q30 48 36 30 Z" fill="{BR}"/>
<ellipse cx="50" cy="73" rx="10" ry="10" fill="{LBR}"/>
<ellipse cx="50" cy="71" rx="6" ry="4.5" fill="{INK}"/>
{eye(42, 46, 3.2)}{eye(58, 46, 3.2)}
<circle cx="41" cy="45" r="1" fill="{W}" stroke="none"/><circle cx="57" cy="45" r="1" fill="{W}" stroke="none"/>
'''

GOOSE, GOOSED, NECK = "#9C8A74", "#6E5F50", "#3A3A3A"
I["Goose"] = f'''
<path d="M40 80 L38 92 M58 80 L60 92" fill="none" stroke="{INK}" stroke-width="3"/>
<path d="M32 94 L38 91 L44 94 Z M54 94 L60 91 L66 94 Z" fill="{INK}"/>
<path d="M82 56 L96 50 L92 66 Z" fill="{NECK}"/>
<path d="M20 62 Q22 46 44 48 Q70 46 86 58 Q90 72 76 78 Q50 86 30 78 Q18 72 20 62 Z" fill="{GOOSE}"/>
<path d="M26 70 Q46 82 74 76 Q50 88 30 80 Z" fill="#E3D9CA"/>
<path d="M40 56 Q62 50 80 60 Q62 70 44 66 Z" fill="{GOOSED}"/>
<path d="M50 60 Q60 58 70 62" fill="none" stroke="{GOOSE}" stroke-width="1.8"/>
<path d="M26 54 Q20 34 26 18 L35 18 Q31 34 38 52 Z" fill="{NECK}"/>
<ellipse cx="30" cy="17" rx="10" ry="8" fill="{NECK}"/>
<path d="M21 14 L7 18 L21 21 Z" fill="{INK}"/>
<path d="M28 18 Q34 12 39 19 Q35 24 30 24 Z" fill="{W}"/>
<circle cx="27" cy="14" r="1.6" fill="{W}" stroke="none"/>
'''

# ---------------------------------------------------------------- farm & cozy
I["Barn"] = f'''
<path d="M2 92 L98 92 L98 98 L2 98 Z" fill="{G}"/>
<path d="M8 46 L22 26 L50 12 L78 26 L92 46 Z" fill="{CRAN}"/>
<rect x="15" y="44" width="70" height="48" fill="{RED}"/>
<path d="M8 46 L22 26 L50 12 L78 26 L92 46" fill="none" stroke="{W}" stroke-width="3" stroke-linejoin="round"/>
<rect x="42" y="27" width="16" height="13" fill="{STRAW}"/>
<rect x="42" y="27" width="16" height="13" fill="none" stroke="{W}" stroke-width="2.5"/>
<rect x="35" y="60" width="30" height="32" fill="{RED}"/>
<path d="M35 60 L65 92 M65 60 L35 92" fill="none" stroke="{W}" stroke-width="3"/>
<rect x="35" y="60" width="30" height="32" fill="none" stroke="{W}" stroke-width="3"/>
<rect x="20" y="54" width="9" height="9" fill="{W}"/><rect x="71" y="54" width="9" height="9" fill="{W}"/>
'''

_tines = "".join(thick(f"M48 62 L{16 + i * 7.4:.1f} {92 - abs(i - 4.5) * 0.6:.1f}", GRAY, 2.2, 4.6) for i in range(8))
I["Rake"] = f'''
{thick("M86 6 L48 62", LBR, 5, 9)}
{_tines}
{thick("M14 92 Q46 98 72 90", GRAY, 3.5, 7.5)}
<rect x="42" y="56" width="12" height="10" rx="2" fill="{G}" transform="rotate(35 48 61)"/>
{maple(84, 82, 0.28, 20, RED, 7)}{maple(20, 70, 0.24, -25, GOLD, 8)}{maple(70, 54, 0.22, 40, OR, 8)}
'''

I["Scarecrow"] = f'''
<rect x="46" y="44" width="8" height="54" fill="{BR}"/>
<path d="M12 50 l-8 -4 M12 53 l-9 2 M12 56 l-7 6 M88 50 l8 -4 M88 53 l9 2 M88 56 l7 6 M38 80 l-3 8 M44 80 l0 9 M56 80 l0 9 M62 80 l3 8" fill="none" stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>
<path d="M12 44 L88 44 L88 59 L67 59 L66 82 L34 82 L33 59 L12 59 Z" fill="{RED}"/>
<path d="M24 44 L24 59 M76 44 L76 59 M42 46 L42 82 M58 46 L58 82 M12 52 L88 52 M34 70 L66 70" fill="none" stroke="{CRAN}" stroke-width="2"/>
<rect x="52" y="62" width="10" height="10" fill="{GOLD}" transform="rotate(8 57 67)"/>
<circle cx="50" cy="31" r="13" fill="#E3C48A"/>
{eye(45, 30, 2.4)}{eye(55, 30, 2.4)}
<path d="M43 36 Q50 41 57 36" fill="none" stroke-width="1.8"/>
<path d="M45 36 l0 3 M50 38 l0 3 M55 36 l0 3" fill="none" stroke-width="1.3"/>
<path d="M38 20 Q38 5 50 5 Q62 5 62 20 Z" fill="{BR}"/>
<rect x="38" y="15" width="24" height="4.5" fill="{GOLD}"/>
<ellipse cx="50" cy="21" rx="23" ry="5" fill="{BR}"/>
'''

I["Scarf"] = f'''
<path d="M48 42 L62 40 L76 82 L61 86 Z" fill="{DOR}"/>
<path d="M53 56 L67 53 L70 62 L56 65 Z" fill="{GOLD}"/>
<path d="M62 84 l-2 8 M66 83 l0 9 M70 82 l2 8 M74 81 l3 8" fill="none" stroke="{DOR}" stroke-width="2.6" stroke-linecap="round"/>
<path d="M30 40 L46 40 L50 86 L34 88 Z" fill="{OR}"/>
<path d="M31 56 L47 56 L48 64 L32 66 Z" fill="{GOLD}"/>
<path d="M32 72 L48 71 L48.6 76 L32.6 77 Z" fill="{BR}"/>
<path d="M35 88 l-1 8 M39 88 l0 8 M43 87 l0 8 M47 87 l1 8" fill="none" stroke="{OR}" stroke-width="2.6" stroke-linecap="round"/>
<path d="M14 28 Q50 10 86 28 Q90 42 78 46 Q50 32 22 46 Q10 42 14 28 Z" fill="{OR}"/>
<path d="M30 22 L30 40 M44 18 L44 36 M58 18 L58 36 M72 22 L72 40" fill="none" stroke="{GOLD}" stroke-width="3"/>
'''

I["Tractor"] = f'''
<rect x="70" y="26" width="6" height="22" fill="{GRAY}"/>
<rect x="44" y="44" width="44" height="24" rx="4" fill="{G}"/>
<path d="M80 50 L80 62 M84 50 L84 62" fill="none" stroke="{DG}" stroke-width="2"/>
<path d="M16 22 L46 22 L46 68 L16 68 Z" fill="{G}"/>
<rect x="12" y="18" width="38" height="7" rx="2" fill="{DG}"/>
<rect x="21" y="29" width="20" height="18" fill="{LBLUE}"/>
<circle cx="30" cy="72" r="21" fill="{INK}"/>
<circle cx="30" cy="72" r="11" fill="{GOLD}"/><circle cx="30" cy="72" r="3.5" fill="{INK}" stroke="none"/>
<circle cx="76" cy="80" r="13" fill="{INK}"/>
<circle cx="76" cy="80" r="6.5" fill="{GOLD}"/><circle cx="76" cy="80" r="2" fill="{INK}" stroke="none"/>
<path d="M24 33 L30 33" stroke="{W}" stroke-width="2.5" stroke-linecap="round"/>
'''

# ---------------------------------------------------------------- tradition
HAT = "#4A4A52"
I["Pilgrim Hat"] = f'''
<ellipse cx="50" cy="76" rx="45" ry="13" fill="{HAT}"/>
<path d="M28 76 L32 24 Q50 18 68 24 L72 76 Q50 83 28 76 Z" fill="{HAT}"/>
<ellipse cx="50" cy="24" rx="18" ry="5" fill="#5E5E68"/>
<path d="M30 58 Q50 64 70 58 L71 71 Q50 77 29 71 Z" fill="{BR}"/>
<rect x="40" y="57" width="20" height="18" rx="2" fill="{GOLD}"/>
<rect x="45" y="62" width="10" height="8" fill="{BR}"/>
{hilite("M36 30 L34 52", 3)}
'''

I["Mayflower"] = f'''
<rect x="34" y="8" width="4.5" height="58" fill="{DBR}"/>
<rect x="60" y="4" width="4.5" height="62" fill="{DBR}"/>
<path d="M64.5 4 L78 8 L64.5 12 Z" fill="{RED}"/>
<path d="M22 18 Q36 14 50 18 Q53 28 50 38 Q36 34 22 38 Q19 28 22 18 Z" fill="{CREAM}"/>
<path d="M24 42 Q36 39 49 42 Q51 50 49 56 Q36 54 24 56 Q22 50 24 42 Z" fill="{CREAM}"/>
<path d="M46 14 Q62 10 78 14 Q81 26 78 38 Q62 34 46 38 Q43 26 46 14 Z" fill="{CREAM}"/>
<path d="M48 42 Q62 39 76 42 Q78 50 76 56 Q62 54 48 56 Q46 50 48 42 Z" fill="{CREAM}"/>
<path d="M8 64 L92 58 Q88 80 72 84 L28 84 Q14 80 8 64 Z" fill="{BR}"/>
<path d="M72 50 L92 48 L92 60 L72 62 Z" fill="{BR}"/>
<path d="M12 70 Q50 70 88 66" fill="none" stroke="{GOLD}" stroke-width="3"/>
<g fill="{DBR}" stroke="none"><circle cx="32" cy="76" r="2.4"/><circle cx="46" cy="76" r="2.4"/><circle cx="60" cy="75" r="2.4"/><circle cx="74" cy="74" r="2.4"/></g>
<path d="M2 84 Q14 76 26 84 Q38 92 50 84 Q62 76 74 84 Q86 92 98 84 L98 98 L2 98 Z" fill="{BLUE}"/>
{hilite("M10 90 Q18 86 24 90 M58 92 Q66 88 72 92", 2.5)}
'''

I["Football"] = f'''
<g transform="rotate(-30 50 50)">
<path d="M8 50 Q50 8 92 50 Q50 92 8 50 Z" fill="{BR}"/>
<path d="M22 36 Q18 50 22 64 M78 36 Q82 50 78 64" fill="none" stroke="{W}" stroke-width="3.5" stroke-linecap="round"/>
<path d="M34 50 L66 50" fill="none" stroke="{W}" stroke-width="3.5" stroke-linecap="round"/>
<path d="M38 45 L38 55 M44 45 L44 55 M50 45 L50 55 M56 45 L56 55 M62 45 L62 55" fill="none" stroke="{W}" stroke-width="3" stroke-linecap="round"/>
</g>
'''

I["Candle"] = f'''
<circle cx="50" cy="22" r="16" fill="{GOLD}" opacity="0.25" stroke="none"/>
<ellipse cx="50" cy="86" rx="34" ry="8" fill="{GOLD}"/>
<rect x="33" y="38" width="34" height="48" rx="3" fill="{CREAM}"/>
<ellipse cx="50" cy="38" rx="17" ry="4" fill="#FFF8E8"/>
<path d="M58 38 Q60 46 58 50 Q56 46 56 39" fill="#FFF8E8"/>
<path d="M50 36 L50 30" stroke-width="2"/>
<path d="M50 8 Q61 20 57 28 Q54 33 50 33 Q43 32 43 27 Q43 19 50 8 Z" fill="{OR}"/>
<path d="M50 18 Q55 25 53 28 Q51 30 49 29 Q46 27 47 24 Q47 21 50 18 Z" fill="{GOLD}" stroke="none"/>
<path d="M34 54 Q50 58 66 54" fill="none" stroke="{OR}" stroke-width="3"/>
{maple(22, 84, 0.26, -35, RED, 7)}{maple(78, 84, 0.26, 35, OR, 7)}
{hilite("M39 46 L39 78", 3)}
'''

I["Thankful"] = f'''
<path d="M50 30 C34 20 37 4 46 6 Q50 8 50 13 Q50 8 54 6 C63 4 66 20 50 30 Z" fill="{RED}"/>
<path d="M14 84 L30 96 L24 100 L8 90 Z M86 84 L70 96 L76 100 L92 90 Z" fill="{BLUE}"/>
<path d="M50 34 Q42 36 40 50 L34 68 Q30 76 20 82 L32 94 Q44 88 50 80 Z" fill="{SKIN}"/>
<path d="M50 34 Q58 36 60 50 L66 68 Q70 76 80 82 L68 94 Q56 88 50 80 Z" fill="{SKIN}"/>
<path d="M50 36 L50 80" fill="none" stroke-width="1.8"/>
<path d="M43 58 Q38 64 41 72 M57 58 Q62 64 59 72" fill="none" stroke-width="1.8"/>
<path d="M16 14 l0 8 M12 18 l8 0 M84 22 l0 8 M80 26 l8 0" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
'''


def _person(x, top, s, shirt, hair):
    hr, bw = 9 * s, 13 * s
    hy = top + hr
    by = hy + hr + 2
    return (f'<rect x="{x - 6 * s:.1f}" y="{by + 30 * s:.1f}" width="{5 * s:.1f}" height="{14 * s:.1f}" fill="{DBR}"/>'
            f'<rect x="{x + 1 * s:.1f}" y="{by + 30 * s:.1f}" width="{5 * s:.1f}" height="{14 * s:.1f}" fill="{DBR}"/>'
            f'<path d="M{x - bw:.1f} {by + 32 * s:.1f} L{x - bw * 0.8:.1f} {by + 4 * s:.1f} Q{x:.1f} {by - 3 * s:.1f} {x + bw * 0.8:.1f} {by + 4 * s:.1f} L{x + bw:.1f} {by + 32 * s:.1f} Z" fill="{shirt}"/>'
            f'<circle cx="{x}" cy="{hy:.1f}" r="{hr:.1f}" fill="{SKIN}"/>'
            f'<path d="M{x - hr:.1f} {hy:.1f} Q{x - hr:.1f} {top - 2 * s:.1f} {x:.1f} {top - 1 * s:.1f} Q{x + hr:.1f} {top - 2 * s:.1f} {x + hr:.1f} {hy:.1f} Q{x:.1f} {hy - hr * 0.7:.1f} {x - hr:.1f} {hy:.1f} Z" fill="{hair}"/>'
            f'{eye(x - 3 * s, hy + 1, 1.5 * s)}{eye(x + 3 * s, hy + 1, 1.5 * s)}'
            f'<path d="M{x - 3 * s:.1f} {hy + 4.5 * s:.1f} Q{x:.1f} {hy + 7 * s:.1f} {x + 3 * s:.1f} {hy + 4.5 * s:.1f}" fill="none" stroke-width="1.4"/>')


I["Family"] = f'''
{thick("M33 54 L44 66", SKIN, 3.5, 7)}{thick("M67 54 L56 66", SKIN, 3.5, 7)}
{_person(21, 18, 1.0, BLUE, BR)}
{_person(79, 18, 1.0, CRAN, GOLD)}
{_person(50, 46, 0.72, OR, DBR)}
<path d="M50 38 C40 31 42 21 48 22 Q50 23 50 26 Q50 23 52 22 C58 21 60 31 50 38 Z" fill="{RED}"/>
'''

ICONS = I
