"""Home Maintenance theme - icon library.

Drawing style (see theme.json "drawing"): the house style of the shower themes - soft flat cartoon
clip-art, rounded simple shapes, one shared warm dark outline added by engine.svgkit.wrap_icon().
Palette: warm brick, sage, slate blue, mustard, cream, wood and soft steel. Each picture is the
object being cared for plus the tool or trick that does the job. Every icon is inner SVG markup on
a 100x100 canvas, drawn back to front, using only the palette constants below.

To add an icon: I["Name"] = f'''...shapes...'''  then list "Name" in a preset in theme.json.
Keep it readable at 0.6 inch.
"""

BRICK, DBRICK, PEACH = "#C8664F", "#9E4A3A", "#F2C7B4"
SAGE, DSAGE, LSAGE = "#8FB08A", "#5E8463", "#C9DDC4"
SLATE, LSLATE, PALE, WATER = "#5C7A99", "#A9C1D9", "#E6EEF5", "#7FB3D9"
GOLD, LGOLD, AMBER = "#E3B04B", "#F6DE97", "#E9894A"
WOOD, DWOOD, LWOOD = "#B07A4F", "#7A5233", "#D9AE7E"
STEEL, LSTEEL, DSTEEL = "#B4B6C2", "#DADCE3", "#7C8090"
CREAM, W, INK, RED, COPPER = "#FBF3E4", "#FFFFFF", "#3A302B", "#D9534F", "#D08A55"
SKIN = "#E9B892"


def thick(d, fill, w=5, ow=9, cap="round"):
    """Thick line: dark outline pass, then the colour on top."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{ow}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>')


def hilite(d, w=3):
    return f'<path d="{d}" fill="none" stroke="{W}" stroke-width="{w}" stroke-linecap="round"/>'


def drop(x, y, s=1.0, fill=WATER):
    """Water drop with its tip at (x, y); s=1 is about 10 wide, 14 tall."""
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0 0 Q7 8 5 11 Q0 16 -5 11 Q-7 8 0 0 Z" fill="{fill}"/>')


def bubble(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{W}" stroke-width="1.5"/>'


def sparkle(x, y, s=1.0, col=GOLD):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0 -7 Q1 -1 7 0 Q1 1 0 7 Q-1 1 -7 0 Q-1 -1 0 -7 Z" '
            f'fill="{col}" stroke-width="1.2"/>')


def arrow(d, col=DSAGE, w=3.2):
    """A plain arrow line in one colour (no outline pass); arrowhead added by the caller."""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, ang, col=DSAGE, s=1.0):
    """Arrowhead whose point is at (x, y), pointing at angle ang (0 = right)."""
    return (f'<path transform="translate({x},{y}) rotate({ang}) scale({s})" d="M0 0 L-9 -6 L-7 0 L-9 6 Z" fill="{col}" '
            f'stroke="{col}" stroke-width="1"/>')


def puff(x, y, r, fill=LSTEEL):
    return (f'<path d="M{x - r} {y} a{r * 0.6} {r * 0.6} 0 0 1 {r * 0.5} {-r * 0.7} a{r * 0.7} {r * 0.7} 0 0 1 {r * 1.1} {-r * 0.1} '
            f'a{r * 0.6} {r * 0.6} 0 0 1 {r * 0.4} {r * 0.8} Z" fill="{fill}" stroke-width="1.4"/>')


def bucket(x, y, w=26, h=22, fill=SLATE):
    """Bucket with its top-left rim at (x, y)."""
    return (f'<path d="M{x + w * 0.2} {y - 2} Q{x + w / 2} {y - h * 0.7} {x + w * 0.8} {y - 2}" fill="none" stroke-width="2"/>'
            f'<path d="M{x} {y} L{x + w} {y} L{x + w - 4} {y + h} L{x + 4} {y + h} Z" fill="{fill}"/>'
            f'<rect x="{x - 1.5}" y="{y - 2}" width="{w + 3}" height="5" rx="2" fill="{LSLATE}"/>')


def screwdriver(x, y, ang, s=1.0, handle=AMBER):
    """Screwdriver with its tip at (x, y), pointing at angle ang (0 = right)."""
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
            f'<rect x="-30" y="-2" width="20" height="4" fill="{STEEL}"/>'
            f'<path d="M-10 -1.5 L0 -0.6 L0 0.6 L-10 1.5 Z" fill="{STEEL}"/>'
            f'<rect x="-52" y="-6" width="24" height="12" rx="5" fill="{handle}"/>'
            f'<path d="M-48 -2 L-34 -2" fill="none" stroke="{W}" stroke-width="2" stroke-linecap="round"/></g>')


I = {}

# ---------------------------------------------------------------- B: appliances & laundry
I["Washer Hoses"] = f'''
<rect x="16" y="8" width="68" height="26" rx="4" fill="{CREAM}"/>
<rect x="22" y="14" width="56" height="14" rx="3" fill="{LSTEEL}"/>
<rect x="8" y="80" width="84" height="18" rx="3" fill="{W}"/>
<circle cx="24" cy="89" r="3" fill="{LSTEEL}"/><circle cx="76" cy="89" r="3" fill="{LSTEEL}"/>
{thick("M34 22 C34 50 22 62 24 84", STEEL, 7, 12)}
{thick("M66 22 C66 50 78 62 76 84", STEEL, 7, 12)}
<path d="M34 30 C34 50 22 62 24 82 M66 30 C66 50 78 62 76 82" fill="none" stroke="{DSTEEL}" stroke-width="2.4" stroke-dasharray="2 3" stroke-linecap="butt"/>
<rect x="28" y="24" width="12" height="9" rx="2" fill="{GOLD}"/>
<rect x="60" y="24" width="12" height="9" rx="2" fill="{GOLD}"/>
<rect x="24" y="10" width="20" height="7" rx="3.5" fill="{RED}"/>
<rect x="56" y="10" width="20" height="7" rx="3.5" fill="{SLATE}"/>
'''

I["Washer Tub Clean"] = f'''
<rect x="14" y="12" width="72" height="82" rx="6" fill="{W}"/>
<path d="M14 30 L86 30" fill="none" stroke-width="2"/>
<rect x="20" y="17" width="20" height="8" rx="2" fill="{LSTEEL}"/>
<circle cx="74" cy="21" r="4.5" fill="{LSLATE}"/>
<circle cx="50" cy="62" r="25" fill="{STEEL}"/>
<circle cx="50" cy="62" r="19" fill="{PALE}"/>
<path d="M32 66 Q41 60 50 66 Q59 72 68 66 L68 70 Q60 82 50 81 Q38 81 32 70 Z" fill="{WATER}" stroke-width="1.5"/>
{bubble(44, 56, 3.2)}{bubble(55, 52, 2.4)}{bubble(51, 61, 2)}{bubble(60, 60, 1.8)}
<rect x="40" y="2" width="20" height="9" rx="4.5" fill="{SAGE}"/>
{sparkle(68, 8, 0.7)}{sparkle(30, 6, 0.55, LGOLD)}
'''

I["Lint Screen Scrub"] = f'''
<path d="M18 22 L72 22 Q78 22 78 28 L78 84 Q78 90 72 90 L24 90 Q18 90 18 84 Z" fill="{STEEL}"/>
<rect x="24" y="30" width="48" height="54" rx="3" fill="{LSTEEL}"/>
<path d="M30 30 L30 84 M36 30 L36 84 M42 30 L42 84 M48 30 L48 84 M54 30 L54 84 M60 30 L60 84 M66 30 L66 84 M24 37 L72 37 M24 44 L72 44 M24 51 L72 51 M24 58 L72 58 M24 65 L72 65 M24 72 L72 72 M24 79 L72 79" fill="none" stroke="{STEEL}" stroke-width="1.2"/>
<path d="M30 52 Q32 40 46 42 Q62 40 64 54 Q66 68 48 68 Q30 68 30 52 Z" fill="{WATER}" stroke-width="1.8"/>
{hilite("M38 50 Q42 46 48 46", 2.5)}
<rect x="40" y="12" width="20" height="10" rx="3" fill="{SLATE}"/>
<g transform="rotate(-30 80 30)"><rect x="66" y="22" width="30" height="12" rx="4" fill="{AMBER}"/>
<path d="M68 34 L68 41 M73 34 L73 41 M78 34 L78 41 M83 34 L83 41 M88 34 L88 41 M93 34 L93 41" fill="none" stroke-width="2"/></g>
'''

I["Dryer Vent"] = f'''
<path d="M6 34 L52 34 L52 74 L6 74 Z" fill="{LSTEEL}"/>
<path d="M14 34 L14 74 M22 34 L22 74 M30 34 L30 74 M38 34 L38 74 M46 34 L46 74" fill="none" stroke="{STEEL}" stroke-width="2.2"/>
<ellipse cx="52" cy="54" rx="7" ry="20" fill="{STEEL}"/>
<ellipse cx="52" cy="54" rx="4" ry="15" fill="{DSTEEL}"/>
{thick("M52 54 L94 54", SLATE, 4, 8)}
<g transform="translate(64 54)">
<path d="M-10 -14 L-10 14 M-6 -16 L-6 16 M-2 -16 L-2 16 M2 -16 L2 16 M6 -16 L6 16 M10 -14 L10 14" fill="none" stroke="{INK}" stroke-width="2.4"/>
<path d="M-10 -14 L-10 14 M-6 -16 L-6 16 M-2 -16 L-2 16 M2 -16 L2 16 M6 -16 L6 16 M10 -14 L10 14" fill="none" stroke="{GOLD}" stroke-width="1.2"/></g>
{puff(78, 30, 9)}{puff(84, 84, 7)}{puff(70, 88, 6)}
'''

I["Fridge Coils"] = f'''
<rect x="16" y="4" width="54" height="66" rx="5" fill="{W}"/>
<path d="M16 28 L70 28" fill="none" stroke-width="2"/>
<rect x="60" y="10" width="4" height="12" rx="2" fill="{STEEL}"/><rect x="60" y="34" width="4" height="22" rx="2" fill="{STEEL}"/>
<rect x="16" y="70" width="54" height="22" fill="{DSTEEL}"/>
<path d="M20 74 L66 74 Q68 76 66 78 L20 78 Q18 80 20 82 L66 82 Q68 84 66 86 L20 86" fill="none" stroke="{STEEL}" stroke-width="2.2"/>
{thick("M95 30 L66 74", LSLATE, 6, 10)}
<path d="M58 70 L74 82 L70 86 L54 74 Z" fill="{SLATE}"/>
{puff(44, 96, 6)}{puff(30, 97, 5)}
'''

I["Fridge Door Seal"] = f'''
<rect x="18" y="4" width="64" height="92" rx="6" fill="{W}"/>
<path d="M50 4 L50 96" fill="none" stroke-width="2.2"/>
<rect x="40" y="30" width="5" height="28" rx="2.5" fill="{STEEL}"/>
<rect x="55" y="30" width="5" height="28" rx="2.5" fill="{STEEL}"/>
<g transform="rotate(-12 64 70)">
<rect x="48" y="60" width="44" height="22" rx="2" fill="{SAGE}"/>
<rect x="52" y="64" width="36" height="14" rx="1" fill="{LSAGE}" stroke-width="1.4"/>
<circle cx="70" cy="71" r="5" fill="{SAGE}" stroke-width="1.4"/></g>
{arrow("M84 52 L94 44", DSAGE, 3)}{head(95, 43, -40, DSAGE, 0.7)}
'''

I["Dishwasher Filter"] = f'''
<path d="M8 22 L8 12 Q8 6 16 6 L38 6 L38 12 L18 12 L18 22 Z" fill="{STEEL}"/>
<path d="M12 26 L12 46 M16 26 L16 44" fill="none" stroke="{WATER}" stroke-width="3"/>
<ellipse cx="50" cy="84" rx="34" ry="9" fill="{STEEL}"/>
<ellipse cx="50" cy="82" rx="26" ry="6" fill="{LSTEEL}"/>
<path d="M34 46 L34 80 Q50 86 66 80 L66 46 Z" fill="{LSTEEL}"/>
<path d="M38 48 L38 82 M44 48 L44 84 M50 48 L50 84 M56 48 L56 84 M62 48 L62 82 M34 56 Q50 61 66 56 M34 66 Q50 71 66 66 M34 75 Q50 80 66 75" fill="none" stroke="{STEEL}" stroke-width="1.3"/>
<ellipse cx="50" cy="46" rx="16" ry="5" fill="{SLATE}"/>
<rect x="44" y="34" width="12" height="12" rx="2" fill="{SLATE}"/>
{drop(24, 50, 0.7)}{drop(78, 60, 0.6)}
'''

I["Disposal Baffle"] = f'''
<rect x="6" y="20" width="88" height="74" rx="14" fill="{LSTEEL}"/>
<rect x="14" y="28" width="72" height="58" rx="10" fill="{PALE}"/>
<circle cx="46" cy="58" r="22" fill="{STEEL}"/>
<circle cx="46" cy="58" r="17" fill="{INK}"/>
<path d="M46 58 L46 41 M46 58 L62 52 M46 58 L56 72 M46 58 L36 72 M46 58 L30 52" fill="none" stroke="{DSTEEL}" stroke-width="2.4"/>
<circle cx="46" cy="58" r="4" fill="{DSTEEL}"/>
<circle cx="36" cy="49" r="2" fill="{LWOOD}" stroke="none"/><circle cx="55" cy="66" r="2" fill="{LWOOD}" stroke="none"/>
{thick("M60 50 L92 8", SAGE, 5, 9)}
<g transform="rotate(-53 62 46)"><rect x="46" y="40" width="22" height="12" rx="3" fill="{W}"/>
<path d="M48 40 L48 34 M52 40 L52 34 M56 40 L56 34 M60 40 L60 34 M64 40 L64 34" fill="none" stroke-width="2"/></g>
'''

I["Range Hood Filter"] = f'''
<path d="M14 18 Q26 12 22 4 M30 18 Q42 12 38 4" fill="none" stroke="{STEEL}" stroke-width="2.4"/>
<g transform="rotate(-14 40 46)">
<rect x="14" y="20" width="54" height="40" rx="3" fill="{STEEL}"/>
<rect x="19" y="25" width="44" height="30" fill="{LSTEEL}"/>
<path d="M19 31 L63 31 M19 37 L63 37 M19 43 L63 43 M19 49 L63 49 M26 25 L26 55 M34 25 L34 55 M42 25 L42 55 M50 25 L50 55 M58 25 L58 55" fill="none" stroke="{STEEL}" stroke-width="1.3"/></g>
<path d="M6 52 L72 52 L66 92 L12 92 Z" fill="{WATER}"/>
<path d="M6 52 L72 52" fill="none" stroke-width="2.6"/>
{bubble(22, 64, 3)}{bubble(52, 70, 2.5)}{bubble(36, 78, 2)}
<rect x="74" y="40" width="20" height="52" rx="2" fill="{AMBER}"/>
<rect x="74" y="34" width="20" height="8" rx="2" fill="{GOLD}"/>
<circle cx="84" cy="64" r="7" fill="{W}"/>
'''

I["Coffee Maker Descale"] = f'''
<path d="M10 14 L56 14 L56 24 L30 24 L30 84 L56 84 L56 94 L10 94 Z" fill="{SLATE}"/>
<rect x="10" y="8" width="46" height="8" rx="3" fill="{SLATE}"/>
<circle cx="20" cy="44" r="3" fill="{RED}" stroke-width="1.4"/>
<path d="M32 50 L56 50 L54 82 L34 82 Z" fill="{PALE}"/>
<path d="M33 64 L55 64 L54 82 L34 82 Z" fill="{LGOLD}" stroke-width="1.5"/>
<path d="M56 56 Q64 58 62 66 Q60 72 55 72" fill="none" stroke-width="2.6"/>
<path d="M70 38 L70 30 L78 30 L78 38 L84 46 L84 92 L64 92 L64 46 Z" fill="{PALE}"/>
<path d="M64 58 L84 58 L84 92 L64 92 Z" fill="{LGOLD}" stroke-width="1.5"/>
<rect x="64" y="66" width="20" height="14" fill="{W}"/>
<rect x="69" y="24" width="10" height="7" rx="1.5" fill="{SAGE}"/>
{hilite("M68 50 L68 54", 2.2)}
'''

# ---------------------------------------------------------------- I: plumbing & drains
I["Baking Soda Flush"] = f'''
<ellipse cx="44" cy="80" rx="38" ry="14" fill="{LSTEEL}"/>
<ellipse cx="44" cy="80" rx="12" ry="5" fill="{DSTEEL}"/>
<path d="M30 78 Q28 66 36 64 Q38 56 46 58 Q54 54 58 62 Q64 64 60 76 Q46 84 30 78 Z" fill="{W}" stroke-width="1.8"/>
{bubble(40, 68, 3)}{bubble(50, 64, 2.4)}{bubble(52, 72, 2)}
<g transform="rotate(35 72 30)">
<rect x="58" y="10" width="28" height="38" rx="2" fill="{AMBER}"/>
<path d="M58 10 L86 10 L82 4 L62 4 Z" fill="{GOLD}"/>
<circle cx="72" cy="30" r="8" fill="{W}"/></g>
<path d="M58 46 Q56 52 54 58 M62 48 Q60 54 60 60" fill="none" stroke="{W}" stroke-width="3" stroke-dasharray="1 4"/>
'''

I["Drain Snake"] = f'''
<ellipse cx="50" cy="86" rx="34" ry="10" fill="{LSTEEL}"/>
<ellipse cx="50" cy="86" rx="13" ry="5" fill="{DSTEEL}"/>
<path d="M46 86 L46 20 L54 20 L54 86 Z" fill="{SAGE}"/>
<path d="M46 30 L41 34 L46 36 M46 42 L41 46 L46 48 M46 54 L41 58 L46 60 M46 66 L41 70 L46 72 M54 30 L59 34 L54 36 M54 42 L59 46 L54 48 M54 54 L59 58 L54 60 M54 66 L59 70 L54 72" fill="{SAGE}" stroke-width="1.6"/>
<circle cx="50" cy="12" r="10" fill="{SAGE}"/><circle cx="50" cy="12" r="5" fill="{W}"/>
<path d="M42 74 Q34 70 38 64 Q44 60 40 54 M58 70 Q66 66 62 60 Q58 56 64 50 M44 78 Q50 72 56 78 Q60 82 56 84" fill="none" stroke="{DWOOD}" stroke-width="2.4"/>
'''

I["P-Trap Cleanout"] = f'''
{thick("M26 6 L26 46 Q26 66 44 66 Q62 66 62 46 L62 36 L92 36", W, 12, 17, "butt")}
<rect x="18" y="20" width="16" height="8" rx="2" fill="{GOLD}"/>
<rect x="54" y="38" width="16" height="8" rx="2" fill="{GOLD}"/>
<rect x="76" y="30" width="8" height="13" rx="2" fill="{GOLD}"/>
{hilite("M22 8 L22 18", 2)}
{drop(44, 72, 0.7)}
{bucket(26, 80, 36, 16, SLATE)}
'''

I["Pipe Descaling"] = f'''
<rect x="4" y="22" width="92" height="56" rx="4" fill="{DSTEEL}"/>
<rect x="4" y="30" width="92" height="40" fill="{PALE}"/>
<path d="M4 30 Q10 36 16 32 Q24 38 30 32 Q36 36 40 31 L40 30 Z M4 70 Q12 63 20 68 Q26 62 34 68 L40 70 Z" fill="{WOOD}" stroke-width="1.6"/>
<path d="M62 30 Q70 36 78 32 Q86 37 96 32 L96 30 Z M60 70 Q70 64 80 68 Q88 63 96 68 L96 70 Z" fill="{WOOD}" stroke-width="1.6"/>
{thick("M4 50 L44 50", INK, 3, 3)}
<circle cx="50" cy="50" r="6" fill="{STEEL}"/>
<path d="M54 46 L62 36 M55 53 L64 63 M46 45 L44 34 M46 55 L44 66" fill="none" stroke="{STEEL}" stroke-width="3.4" stroke-dasharray="3 1.6"/>
<path d="M68 40 Q74 50 68 60 M32 40 Q26 50 32 60" fill="none" stroke="{AMBER}" stroke-width="2.4"/>
<rect x="56" y="80" width="38" height="16" rx="8" fill="{GOLD}"/>
<text x="75" y="92" text-anchor="middle" font-family="Fira Sans, Arial, sans-serif" font-weight="800" font-size="11" fill="{INK}" stroke="none">PRO</text>
'''

I["Water Heater Flush"] = f'''
<rect x="38" y="4" width="6" height="12" fill="{COPPER}"/><rect x="58" y="4" width="6" height="12" fill="{COPPER}"/>
<rect x="26" y="14" width="50" height="70" rx="10" fill="{SLATE}"/>
<rect x="26" y="26" width="50" height="4" fill="{LSLATE}" stroke="none"/>
<rect x="44" y="46" width="14" height="18" rx="2" fill="{CREAM}"/>
<rect x="30" y="84" width="8" height="8" fill="{DSTEEL}"/><rect x="64" y="84" width="8" height="8" fill="{DSTEEL}"/>
<rect x="44" y="72" width="8" height="6" rx="1.5" fill="{GOLD}"/>
{thick("M52 75 Q64 75 66 84 Q68 92 80 80", SAGE, 4, 8)}
{bucket(70, 74, 24, 20, WOOD)}
<circle cx="78" cy="78" r="1.6" fill="{DWOOD}" stroke="none"/><circle cx="85" cy="77" r="1.4" fill="{DWOOD}" stroke="none"/>
{hilite("M32 22 L32 70", 2.6)}
'''

I["Anode Rod"] = f'''
<g transform="rotate(14 34 50)">
<rect x="26" y="6" width="16" height="10" rx="2" fill="{STEEL}"/>
<rect x="31" y="16" width="6" height="6" fill="{DSTEEL}"/>
<rect x="28" y="22" width="12" height="72" rx="5" fill="{LSTEEL}"/>
{hilite("M31 28 L31 86", 2)}</g>
<g transform="rotate(-14 66 50)">
<rect x="58" y="6" width="16" height="10" rx="2" fill="{STEEL}"/>
<rect x="63" y="16" width="6" height="6" fill="{DSTEEL}"/>
<path d="M60 22 L72 22 L72 34 Q68 38 70 44 Q72 48 68 52 L67 66 Q70 72 66 76 L66 94 L65 94 L65 74 Q62 66 65 58 Q62 50 64 44 Q60 38 60 34 Z" fill="{WOOD}"/>
<circle cx="66" cy="30" r="1.8" fill="{DWOOD}" stroke="none"/><circle cx="69" cy="46" r="1.6" fill="{DWOOD}" stroke="none"/></g>
<path d="M44 90 L56 90" fill="none" stroke="{DSAGE}" stroke-width="3"/>
{head(58, 90, 0, DSAGE, 0.7)}
'''

I["Sump Pump Test"] = f'''
<rect x="2" y="48" width="96" height="10" fill="{STEEL}"/>
<path d="M22 48 L22 96 L70 96 L70 48 Z" fill="{PALE}"/>
<path d="M22 74 L70 74 L70 96 L22 96 Z" fill="{WATER}" stroke-width="1.6"/>
<rect x="36" y="62" width="20" height="32" rx="4" fill="{SLATE}"/>
{thick("M46 62 L46 30", W, 5, 9)}
<path d="M56 74 L64 70" fill="none" stroke-width="2"/><circle cx="64" cy="70" r="4" fill="{RED}"/>
<g transform="translate(0,8) rotate(-35 80 22)">{bucket(66, 14, 26, 20, AMBER)}</g>
<path d="M64 38 Q61 48 62 58" fill="none" stroke="{WATER}" stroke-width="5" stroke-linecap="round"/>
'''

I["Showerhead Soak"] = f'''
{thick("M6 8 L28 8 Q36 8 38 16 L42 26", STEEL, 6, 11)}
<path d="M26 34 L58 24 Q66 38 54 46 Z" fill="{STEEL}"/>
<path d="M22 28 Q38 20 60 18 L62 26 Q78 58 54 84 Q32 92 20 66 Q14 44 24 34 Z" fill="{PALE}"/>
<path d="M17 58 Q40 50 70 54 Q72 72 54 84 Q32 92 20 66 Z" fill="{LGOLD}" stroke-width="1.6"/>
<path d="M20 26 L62 16" fill="none" stroke="{RED}" stroke-width="4"/>
{bubble(38, 72, 2.4)}{bubble(52, 66, 2)}
{hilite("M26 40 Q24 50 28 58", 2.4)}
'''

I["Toilet Dye Test"] = f'''
<rect x="50" y="20" width="40" height="44" rx="4" fill="{W}"/>
<rect x="46" y="12" width="48" height="10" rx="3" fill="{W}" transform="rotate(-14 70 16)"/>
<path d="M10 58 L88 58 Q88 80 60 82 L62 94 L32 94 L34 82 Q10 78 10 58 Z" fill="{W}"/>
<ellipse cx="40" cy="60" rx="26" ry="5" fill="{LSAGE}"/>
<path d="M22 60 Q40 66 58 60" fill="none" stroke="{SAGE}" stroke-width="3"/>
<rect x="16" y="8" width="16" height="22" rx="3" fill="{SAGE}"/>
<path d="M20 8 L24 0 L28 8 Z" fill="{DSAGE}"/>
<path transform="translate(24,36) scale(0.7)" d="M0 0 Q7 8 5 11 Q0 16 -5 11 Q-7 8 0 0 Z" fill="{SAGE}"/>
<path transform="translate(28,48) scale(0.5)" d="M0 0 Q7 8 5 11 Q0 16 -5 11 Q-7 8 0 0 Z" fill="{SAGE}"/>
'''

I["Shut-Off Valve"] = f'''
{thick("M2 66 L98 66", COPPER, 12, 17, "butt")}
<rect x="36" y="56" width="28" height="20" rx="3" fill="{GOLD}"/>
<rect x="45" y="36" width="10" height="20" fill="{GOLD}"/>
<circle cx="50" cy="28" r="18" fill="{RED}"/>
<circle cx="50" cy="28" r="10" fill="{W}"/>
<path d="M50 18 L50 38 M40 28 L60 28" fill="none" stroke="{RED}" stroke-width="3.4"/>
<circle cx="50" cy="28" r="3" fill="{RED}"/>
<path d="M76 14 Q86 26 78 40" fill="none" stroke="{DSAGE}" stroke-width="3"/>{head(77, 42, 115, DSAGE, 0.7)}
<path d="M24 42 Q14 30 22 16" fill="none" stroke="{DSAGE}" stroke-width="3"/>{head(23, 14, -65, DSAGE, 0.7)}
{hilite("M8 63 L28 63", 2)}
'''

# ---------------------------------------------------------------- N: air & safety
I["Smoke Alarm"] = f'''
<rect x="0" y="4" width="100" height="8" fill="{CREAM}"/>
<path d="M18 12 Q18 40 50 40 Q82 40 82 12 Z" fill="{W}"/>
<path d="M30 22 L70 22 M28 28 L72 28" fill="none" stroke="{LSTEEL}" stroke-width="2"/>
<circle cx="50" cy="34" r="5" fill="{RED}"/>
<path d="M46 92 L44 60 Q44 50 50 46 Q56 50 56 60 L58 92 Z" fill="{SKIN}"/>
<path d="M44 82 L58 82 L60 96 L42 96 Z" fill="{SAGE}"/>
<path d="M14 48 Q8 40 10 30 M88 48 Q94 40 92 30 M22 50 Q18 46 18 40 M80 50 Q84 46 84 40" fill="none" stroke="{AMBER}" stroke-width="2.6"/>
'''

I["CO Detector"] = f'''
<rect x="18" y="10" width="64" height="84" rx="6" fill="{CREAM}"/>
<rect x="24" y="18" width="52" height="68" rx="10" fill="{W}"/>
<rect x="30" y="28" width="40" height="20" rx="3" fill="{SLATE}"/>
<text x="50" y="44" text-anchor="middle" font-family="Fira Sans, Arial, sans-serif" font-weight="800" font-size="16" fill="{LSAGE}" stroke="none">CO</text>
<circle cx="38" cy="58" r="3" fill="{SAGE}"/><circle cx="50" cy="58" r="3" fill="{LSTEEL}"/><circle cx="62" cy="58" r="3" fill="{LSTEEL}"/>
<path d="M34 68 L66 68 M34 74 L66 74 M34 80 L66 80" fill="none" stroke="{LSTEEL}" stroke-width="2.4"/>
'''

I["GFCI Outlet"] = f'''
<rect x="16" y="6" width="68" height="88" rx="6" fill="{CREAM}"/>
<rect x="26" y="16" width="48" height="68" rx="8" fill="{W}"/>
<path d="M38 24 L38 32 M50 24 L50 32 M42 38 Q44 34 46 38 Z" fill="none" stroke-width="2.6"/>
<path d="M38 66 L38 74 M50 66 L50 74 M42 80 Q44 76 46 80 Z" fill="none" stroke-width="2.6"/>
<rect x="32" y="44" width="16" height="12" rx="2" fill="{INK}"/>
<rect x="52" y="44" width="16" height="12" rx="2" fill="{RED}"/>
<text x="40" y="52.5" text-anchor="middle" font-family="Fira Sans, Arial, sans-serif" font-weight="800" font-size="6" fill="{W}" stroke="none">TEST</text>
<text x="60" y="52.5" text-anchor="middle" font-family="Fira Sans, Arial, sans-serif" font-weight="800" font-size="5" fill="{W}" stroke="none">RESET</text>
<circle cx="66" cy="28" r="3" fill="{SAGE}"/>
<circle cx="50" cy="11" r="2" fill="{STEEL}"/><circle cx="50" cy="89" r="2" fill="{STEEL}"/>
'''

I["HVAC Filter"] = f'''
<rect x="8" y="16" width="84" height="68" rx="3" fill="{WOOD}"/>
<rect x="15" y="23" width="70" height="54" fill="{W}"/>
<path d="M50 23 L50 77 L85 77 L85 23 Z" fill="{STEEL}" stroke="none"/>
<path d="M15 23 L22 77 L29 23 L36 77 L43 23 L50 77 L57 23 L64 77 L71 23 L78 77 L85 23" fill="none" stroke-width="1.8"/>
<rect x="15" y="23" width="70" height="54" fill="none"/>
{arrow("M20 92 L74 92", DSAGE, 4)}{head(84, 92, 0, DSAGE, 1)}
<path d="M58 8 a4 4 0 0 1 8 0 a4 4 0 0 1 8 0 Z" fill="{STEEL}" stroke-width="1.4"/>
'''

I["Condensate Line"] = f'''
{thick("M30 96 L30 46 L80 46", W, 11, 16, "butt")}
{thick("M30 46 L30 30", W, 11, 16, "butt")}
<rect x="22" y="40" width="16" height="12" rx="2" fill="{W}"/>
<rect x="23" y="26" width="14" height="6" rx="2" fill="{LSTEEL}"/>
<g transform="rotate(40 50 18)"><path d="M44 2 L44 -6 L52 -6 L52 2 L58 10 L58 40 L38 40 L38 10 Z" fill="{PALE}"/>
<path d="M38 22 L58 22 L58 40 L38 40 Z" fill="{LGOLD}" stroke-width="1.5"/></g>
<path d="M34 22 Q31 26 31 30" fill="none" stroke="{LGOLD}" stroke-width="3.4" stroke-linecap="round"/>
{drop(86, 50, 0.7)}{drop(90, 66, 0.55)}
<rect x="60" y="60" width="30" height="34" rx="3" fill="{LSTEEL}"/>
<path d="M64 66 L86 66 M64 72 L86 72 M64 78 L86 78 M64 84 L86 84" fill="none" stroke="{STEEL}" stroke-width="2"/>
'''

I["Dehumidifier"] = f'''
<rect x="20" y="8" width="60" height="86" rx="8" fill="{W}"/>
<path d="M28 16 L72 16 M28 21 L72 21 M28 26 L72 26" fill="none" stroke="{LSTEEL}" stroke-width="2.4"/>
<rect x="28" y="34" width="44" height="12" rx="3" fill="{SLATE}"/>
<rect x="31" y="37" width="18" height="6" rx="1" fill="{LSAGE}" stroke="none"/>
<circle cx="64" cy="40" r="3" fill="{SAGE}" stroke-width="1.3"/>
<rect x="24" y="58" width="52" height="30" rx="4" fill="{PALE}"/>
<path d="M24 72 L76 72 L76 84 Q76 88 72 88 L28 88 Q24 88 24 84 Z" fill="{WATER}" stroke-width="1.5"/>
{drop(50, 54, 1.0)}
<rect x="38" y="62" width="24" height="5" rx="2.5" fill="{LSTEEL}" stroke-width="1.3"/>
'''

I["Bath Fan"] = f'''
<rect x="0" y="2" width="100" height="8" fill="{CREAM}"/>
<rect x="18" y="10" width="64" height="40" rx="3" fill="{W}"/>
<path d="M26 18 L74 18 M26 25 L74 25 M26 32 L74 32 M26 39 L74 39" fill="none" stroke="{STEEL}" stroke-width="2.6"/>
<path d="M24 92 Q16 82 26 74 Q36 66 28 56 M50 94 Q42 84 52 76 Q62 68 54 58 M76 92 Q68 82 78 74 Q88 66 80 56" fill="none" stroke="{LSLATE}" stroke-width="4"/>
<path d="M76 58 L80 52 L84 58 M52 60 L54 54 L58 60 M28 58 L28 52 L33 57" fill="none" stroke="{LSLATE}" stroke-width="3"/>
'''

I["AC Condenser"] = f'''
<rect x="18" y="30" width="62" height="60" rx="4" fill="{LSTEEL}"/>
<path d="M26 40 L26 82 M32 40 L32 82 M38 40 L38 82 M44 40 L44 82 M50 40 L50 82 M56 40 L56 82 M62 40 L62 82 M68 40 L68 82 M74 40 L74 82" fill="none" stroke="{STEEL}" stroke-width="1.8"/>
<ellipse cx="49" cy="30" rx="31" ry="8" fill="{STEEL}"/>
<ellipse cx="49" cy="30" rx="22" ry="5" fill="{DSTEEL}"/>
<path d="M40 30 L58 30 M49 26 L49 34" fill="none" stroke="{STEEL}" stroke-width="2"/>
<rect x="14" y="88" width="70" height="6" rx="2" fill="{STEEL}"/>
<path d="M92 76 Q98 84 94 92 L82 96" fill="none" stroke-width="2"/>
{thick("M96 92 L90 62", SAGE, 5, 9)}
<path d="M90 60 L84 46 L94 46 Z" fill="{GOLD}"/>
<path d="M84 44 L80 30 M88 44 L88 28 M92 44 L96 30" fill="none" stroke="{WATER}" stroke-width="3"/>
'''

I["Breaker Panel"] = f'''
<rect x="18" y="6" width="54" height="88" rx="4" fill="{STEEL}"/>
<rect x="24" y="12" width="42" height="76" rx="2" fill="{LSTEEL}"/>
<path d="M72 8 L92 16 L92 86 L72 92 Z" fill="{STEEL}"/>
<g fill="{INK}">
<rect x="28" y="18" width="10" height="6" rx="1"/><rect x="52" y="18" width="10" height="6" rx="1"/>
<rect x="28" y="30" width="10" height="6" rx="1"/><rect x="52" y="30" width="10" height="6" rx="1"/>
<rect x="28" y="42" width="10" height="6" rx="1"/><rect x="52" y="42" width="10" height="6" rx="1"/>
<rect x="28" y="54" width="10" height="6" rx="1"/><rect x="52" y="54" width="10" height="6" rx="1"/>
<rect x="28" y="66" width="10" height="6" rx="1"/><rect x="52" y="66" width="10" height="6" rx="1"/></g>
<path d="M40 21 L50 21 M40 33 L50 33 M40 45 L50 45 M40 57 L50 57" fill="none" stroke="{W}" stroke-width="3.6" stroke-linecap="butt"/>
<path d="M76 30 L88 28 M76 40 L88 38 M76 50 L88 48" fill="none" stroke="{W}" stroke-width="2.4"/>
<g transform="rotate(35 70 80)"><rect x="56" y="76" width="34" height="7" rx="2" fill="{GOLD}"/><path d="M90 76 L97 79.5 L90 83 Z" fill="{CREAM}"/></g>
'''

I["Garage Door"] = f'''
<path d="M6 92 L6 10 L94 10 L94 92" fill="none" stroke="{INK}" stroke-width="7"/>
<path d="M6 92 L6 10 L94 10 L94 92" fill="none" stroke="{BRICK}" stroke-width="3"/>
<rect x="12" y="14" width="76" height="56" fill="{CREAM}"/>
<path d="M12 28 L88 28 M12 42 L88 42 M12 56 L88 56" fill="none" stroke-width="1.8"/>
<rect x="18" y="58" width="64" height="12" fill="{W}"/>
<rect x="2" y="92" width="96" height="4" fill="{STEEL}"/>
<rect x="30" y="80" width="40" height="12" rx="1" fill="{LWOOD}"/>
<path d="M36 86 L50 86 M56 84 L64 84" fill="none" stroke="{WOOD}" stroke-width="1.6"/>
{arrow("M88 66 L88 44", DSAGE, 3.6)}{head(88, 38, -90, DSAGE, 0.9)}
'''

# ---------------------------------------------------------------- G: exterior & yard
I["Gutters"] = f'''
<path d="M0 4 L100 4 L100 30 L0 30 Z" fill="{BRICK}"/>
<path d="M0 16 L100 16 M14 4 L14 16 M34 4 L34 16 M54 4 L54 16 M74 4 L74 16 M94 4 L94 16 M24 16 L24 30 M44 16 L44 30 M64 16 L64 30 M84 16 L84 30" fill="none" stroke="{DBRICK}" stroke-width="1.6"/>
<path d="M12 46 Q10 34 18 32 Q22 24 30 30 Q36 22 42 30 Q50 26 52 34" fill="{SAGE}" stroke-width="1.6"/>
<path d="M58 30 L60 24 Q66 22 66 30 Z M30 30 Q26 22 34 22" fill="{AMBER}" stroke-width="1.4"/>
<path d="M2 30 L98 30 L94 48 Q92 52 88 52 L12 52 Q8 52 6 48 Z" fill="{W}"/>
<path d="M2 30 L98 30" fill="none" stroke-width="2.6"/>
{thick("M66 96 L74 60", AMBER, 5, 9)}
<path d="M62 30 Q60 46 72 56 L84 52 Q90 40 84 26 Z" fill="{AMBER}"/>
<path d="M20 40 L26 34 M40 42 L48 38" fill="none" stroke="{DWOOD}" stroke-width="1.6"/>
'''

I["Downspout Extension"] = f'''
<rect x="0" y="0" width="30" height="80" fill="{CREAM}"/>
<path d="M0 16 L30 16 M0 32 L30 32 M0 48 L30 48 M0 64 L30 64" fill="none" stroke="{LWOOD}" stroke-width="1.6"/>
<path d="M0 80 L100 80 L100 100 L0 100 Z" fill="{SAGE}"/>
{thick("M42 0 L42 54 Q42 66 54 70 L86 82", W, 11, 16, "butt")}
<path d="M86 76 L96 86 L80 90 Z" fill="{W}"/>
<path d="M76 92 L98 92 L98 98 L72 98 Z" fill="{LSTEEL}"/>
{drop(92, 88, 0.6)}
{arrow("M52 92 L64 92", DSAGE, 3)}{head(70, 92, 0, DSAGE, 0.7)}
'''

I["Hose Washers"] = f'''
{thick("M2 70 Q20 70 30 60 Q38 52 46 54", SAGE, 12, 17)}
<path d="M42 44 L58 40 L64 64 L48 68 Z" fill="{GOLD}"/>
<path d="M46 50 L60 46 M48 58 L62 54" fill="none" stroke-width="1.6"/>
<ellipse cx="62" cy="52" rx="5" ry="13" fill="{GOLD}" transform="rotate(-14 62 52)"/>
<ellipse cx="62" cy="52" rx="2.6" ry="8" fill="{DWOOD}" transform="rotate(-14 62 52)"/>
<circle cx="82" cy="34" r="13" fill="{INK}"/>
<circle cx="82" cy="34" r="6" fill="{W}"/>
{hilite("M74 28 Q76 24 80 23", 2)}
{drop(64, 72, 0.7)}{drop(72, 84, 0.55)}
{sparkle(92, 58, 0.6)}
'''

I["Spigot Cover"] = f'''
<rect x="0" y="0" width="100" height="100" fill="{CREAM}"/>
<path d="M0 20 L100 20 M0 40 L100 40 M0 60 L100 60 M0 80 L100 80" fill="none" stroke="{LWOOD}" stroke-width="1.8"/>
<path d="M24 86 L24 50 Q24 20 52 20 Q80 20 80 50 L80 86 Z" fill="{W}"/>
<path d="M24 74 L80 74" fill="none" stroke="{LSTEEL}" stroke-width="2.6"/>
{hilite("M32 54 Q32 34 46 28", 2.6)}
<g transform="translate(52,50)"><path d="M0 -12 L0 12 M-10 -6 L10 6 M-10 6 L10 -6" fill="none" stroke="{LSLATE}" stroke-width="3"/>
<path d="M-3 -10 L0 -7 L3 -10 M-3 10 L0 7 L3 10" fill="none" stroke="{LSLATE}" stroke-width="2"/></g>
'''

I["Sprinkler Blowout"] = f'''
<path d="M0 74 L100 74 L100 100 L0 100 Z" fill="{SAGE}"/>
<path d="M6 74 L9 66 L12 74 M18 74 L21 67 L24 74 M84 74 L87 67 L90 74" fill="{SAGE}" stroke-width="1.4"/>
<rect x="18" y="60" width="12" height="14" rx="2" fill="{INK}"/>
<rect x="21" y="52" width="6" height="8" fill="{DSTEEL}"/>
<path d="M24 50 L10 36 M24 50 L24 30 M24 50 L38 36" fill="none" stroke="{LSLATE}" stroke-width="3.4" stroke-dasharray="2 4"/>
{puff(10, 34, 6, PALE)}{puff(36, 34, 6, PALE)}
<ellipse cx="72" cy="60" rx="20" ry="14" fill="{RED}"/>
<rect x="64" y="42" width="16" height="6" rx="2" fill="{DSTEEL}"/>
<circle cx="72" cy="36" r="7" fill="{W}"/>
<path d="M72 36 L76 32" fill="none" stroke-width="2"/>
<path d="M52 64 Q40 76 30 68" fill="none" stroke="{INK}" stroke-width="2.6"/>
<rect x="58" y="80" width="38" height="16" rx="8" fill="{GOLD}"/>
<text x="77" y="92" text-anchor="middle" font-family="Fira Sans, Arial, sans-serif" font-weight="800" font-size="11" fill="{INK}" stroke="none">PRO</text>
'''

I["Soil Grading"] = f'''
<rect x="4" y="2" width="30" height="58" fill="{CREAM}"/>
<path d="M4 16 L34 16 M4 30 L34 30 M4 44 L34 44" fill="none" stroke="{LWOOD}" stroke-width="1.6"/>
<rect x="4" y="60" width="30" height="16" fill="{STEEL}"/>
<path d="M34 64 Q66 74 100 88 L100 100 L4 100 L4 76 L34 76 Z" fill="{WOOD}"/>
<path d="M34 64 Q66 74 100 88" fill="none" stroke="{DSAGE}" stroke-width="4"/>
{arrow("M48 80 L80 92", W, 3.4)}{head(86, 94, 20, W, 0.8)}
{drop(54, 20, 0.7)}{drop(72, 34, 0.7)}{drop(88, 16, 0.6)}
'''

I["Shrub Clearance"] = f'''
<rect x="0" y="0" width="26" height="100" fill="{CREAM}"/>
<path d="M0 14 L26 14 M0 28 L26 28 M0 42 L26 42 M0 56 L26 56 M0 70 L26 70 M0 84 L26 84" fill="none" stroke="{LWOOD}" stroke-width="1.6"/>
<path d="M44 92 Q34 92 36 80 Q28 72 36 64 Q32 52 44 50 Q48 40 60 44 Q72 38 78 48 Q90 52 86 64 Q94 74 84 82 Q86 92 74 92 Z" fill="{SAGE}"/>
<path d="M52 60 Q56 56 60 60 M66 70 Q70 66 74 70 M48 76 Q52 72 56 76" fill="none" stroke="{DSAGE}" stroke-width="1.8"/>
<rect x="58" y="92" width="8" height="6" fill="{DWOOD}"/>
{arrow("M30 30 L42 30", DBRICK, 3)}{head(28, 30, 180, DBRICK, 0.6)}{head(44, 30, 0, DBRICK, 0.6)}
<g transform="rotate(-25 74 20)">{thick("M54 14 L96 14", STEEL, 4, 8)}{thick("M54 22 L96 26", STEEL, 4, 8)}
<rect x="40" y="10" width="18" height="7" rx="3" fill="{BRICK}"/><rect x="40" y="20" width="18" height="7" rx="3" fill="{BRICK}"/></g>
'''

I["Mower Blade"] = f'''
<path d="M6 60 L18 50 L82 38 L94 46 L82 50 L18 62 Z" fill="{STEEL}"/>
<path d="M18 62 L6 60 L14 66 Z M82 38 L94 46 L86 36 Z" fill="{DSTEEL}"/>
<circle cx="50" cy="50" r="4" fill="{W}"/>
{hilite("M24 54 L44 50", 2)}
<g transform="rotate(-30 58 70)"><rect x="44" y="62" width="44" height="8" rx="1" fill="{DSTEEL}"/>
<path d="M48 62 L48 70 M53 62 L53 70 M58 62 L58 70 M63 62 L63 70 M68 62 L68 70 M73 62 L73 70 M78 62 L78 70" fill="none" stroke="{STEEL}" stroke-width="1.2"/>
<rect x="88" y="61" width="12" height="10" rx="3" fill="{BRICK}"/></g>
{sparkle(88, 32, 0.7)}{sparkle(14, 74, 0.5, LGOLD)}
'''

I["Deck Water Test"] = f'''
<path d="M0 56 L100 56 L100 100 L0 100 Z" fill="{LWOOD}"/>
<path d="M0 70 L100 70 M0 84 L100 84 M30 56 L30 70 M70 70 L70 84 M44 84 L44 100" fill="none" stroke="{WOOD}" stroke-width="2"/>
<ellipse cx="66" cy="62" rx="13" ry="4" fill="{WOOD}" stroke="none"/>
<ellipse cx="26" cy="78" rx="10" ry="4" fill="{WATER}"/>
{hilite("M21 77 L27 76", 1.8)}
<path d="M32 4 L54 4 Q56 22 50 30 L36 30 Q30 22 32 4 Z" fill="{PALE}" transform="translate(4,10) rotate(48 44 18)"/>
<path d="M58 40 Q62 46 64 54" fill="none" stroke="{WATER}" stroke-width="4" stroke-linecap="round"/>
<path d="M82 22 L94 34 M94 22 L82 34" fill="none" stroke="{BRICK}" stroke-width="3.4"/>
'''

I["Chimney Flue"] = f'''
<rect x="6" y="20" width="88" height="78" fill="{BRICK}"/>
<path d="M6 32 L94 32 M6 44 L94 44 M6 56 L94 56 M6 68 L94 68 M6 80 L94 80 M30 20 L30 32 M70 20 L70 32 M18 32 L18 44 M82 32 L82 44 M18 56 L18 68 M82 56 L82 68 M18 80 L18 92 M82 80 L82 92" fill="none" stroke="{DBRICK}" stroke-width="1.6"/>
<rect x="2" y="12" width="96" height="10" rx="2" fill="{LWOOD}"/>
<path d="M24 98 L24 54 Q24 40 50 40 Q76 40 76 54 L76 98 Z" fill="{INK}"/>
<path d="M28 58 Q24 50 32 47 Q36 42 43 45 Q50 41 57 45 Q64 42 68 47 Q76 50 72 58 Q76 66 68 68 Q62 72 56 68 Q50 72 44 68 Q38 72 32 68 Q24 66 28 58 Z" fill="{LGOLD}"/>
<path d="M39 49 Q37 57 39 66 M50 46 Q48 57 50 68 M61 49 Q63 57 61 66" fill="none" stroke="{GOLD}" stroke-width="1.8"/>
<path d="M50 66 L50 76" fill="none" stroke-width="1.6"/>
<path d="M42 76 L58 76 L58 90 L42 90 Z" fill="{RED}"/>
<circle cx="50" cy="80" r="1.8" fill="{W}" stroke-width="1"/>
<path d="M45 85 L55 85" fill="none" stroke="{W}" stroke-width="2"/>
<rect x="76" y="58" width="14" height="5" rx="2.5" fill="{STEEL}"/>
{arrow("M86 70 Q92 76 86 82", W, 2.8)}{head(84, 84, 150, W, 0.6)}
{arrow("M86 52 Q92 46 86 40", W, 2.8)}{head(84, 38, -150, W, 0.6)}
'''

# ---------------------------------------------------------------- O: seal & protect
I["Window Caulk"] = f'''
<rect x="8" y="6" width="56" height="62" rx="2" fill="{W}"/>
<rect x="14" y="12" width="44" height="50" fill="{LSLATE}"/>
<path d="M36 12 L36 62 M14 37 L58 37" fill="none" stroke="{W}" stroke-width="5"/>
<path d="M36 12 L36 62 M14 37 L58 37" fill="none" stroke-width="1.4"/>
{hilite("M18 18 L26 26", 2.4)}
<rect x="4" y="66" width="64" height="6" rx="2" fill="{W}"/>
<path d="M6 72 L40 72" fill="none" stroke="{CREAM}" stroke-width="4"/>
<g transform="rotate(-24 70 78)">
<rect x="44" y="72" width="36" height="12" rx="4" fill="{CREAM}"/>
<path d="M44 76 L36 78 L44 80 Z" fill="{CREAM}"/>
<rect x="80" y="74" width="14" height="8" rx="2" fill="{BRICK}"/>
<path d="M84 82 L80 96 L88 96 L90 82" fill="{BRICK}"/></g>
'''

I["Weatherstrip"] = f'''
<rect x="0" y="0" width="22" height="100" fill="{CREAM}"/>
<rect x="22" y="0" width="10" height="100" fill="{W}"/>
<rect x="32" y="0" width="34" height="100" fill="{WOOD}"/>
<rect x="38" y="8" width="22" height="34" rx="2" fill="{LWOOD}"/><rect x="38" y="56" width="22" height="36" rx="2" fill="{LWOOD}"/>
<rect x="28" y="0" width="6" height="56" fill="{SAGE}" stroke-width="1.6"/>
<circle cx="74" cy="72" r="18" fill="{SAGE}"/>
<circle cx="74" cy="72" r="8" fill="{W}"/>
<path d="M60 62 L33 56" fill="none" stroke="{SAGE}" stroke-width="5"/>
<path d="M76 8 Q86 14 76 20 Q66 26 76 32" fill="none" stroke="{LSLATE}" stroke-width="3"/>
<path d="M70 4 L84 34" fill="none" stroke="{BRICK}" stroke-width="3"/>
'''

I["Door Sweep"] = f'''
<rect x="12" y="0" width="76" height="76" fill="{WOOD}"/>
<rect x="20" y="0" width="60" height="30" rx="2" fill="{LWOOD}"/>
<rect x="20" y="40" width="60" height="30" rx="2" fill="{LWOOD}"/>
<rect x="12" y="74" width="76" height="8" rx="1" fill="{STEEL}"/>
<path d="M14 82 L14 88 M20 82 L20 88 M26 82 L26 88 M32 82 L32 88 M38 82 L38 88 M44 82 L44 88 M50 82 L50 88 M56 82 L56 88 M62 82 L62 88 M68 82 L68 88 M74 82 L74 88 M80 82 L80 88 M86 82 L86 88" fill="none" stroke-width="2.2"/>
<rect x="0" y="88" width="100" height="12" fill="{STEEL}"/>
<path d="M2 50 Q6 46 2 42 M96 50 Q92 46 96 42" fill="none" stroke="{LSLATE}" stroke-width="3"/>
'''

I["Foundation Gaps"] = f'''
<rect x="0" y="40" width="100" height="60" fill="{STEEL}"/>
<rect x="0" y="0" width="100" height="40" fill="{CREAM}"/>
<path d="M0 14 L100 14 M0 28 L100 28" fill="none" stroke="{LWOOD}" stroke-width="1.6"/>
<path d="M0 40 L100 40" fill="none" stroke-width="2.6"/>
<path d="M30 40 L34 54 L28 66 L34 80 L30 96" fill="none" stroke-width="2.6"/>
<path d="M26 54 Q22 48 30 46 Q38 46 36 54 Q40 60 34 64 Q26 64 26 54 Z" fill="{LGOLD}"/>
<g transform="rotate(-30 72 60)">
<rect x="58" y="44" width="22" height="46" rx="6" fill="{SLATE}"/>
<rect x="58" y="58" width="22" height="14" fill="{GOLD}"/>
<rect x="64" y="36" width="10" height="8" rx="2" fill="{DSTEEL}"/>
{thick("M68 36 L68 14", AMBER, 3, 6)}</g>
'''

I["Grout Sealer"] = f'''
<rect x="4" y="4" width="92" height="92" fill="{LSTEEL}"/>
<g fill="{W}"><rect x="8" y="8" width="26" height="26" rx="1.5"/><rect x="38" y="8" width="26" height="26" rx="1.5"/><rect x="68" y="8" width="26" height="26" rx="1.5"/>
<rect x="8" y="38" width="26" height="26" rx="1.5"/><rect x="38" y="38" width="26" height="26" rx="1.5"/><rect x="68" y="38" width="26" height="26" rx="1.5"/>
<rect x="8" y="68" width="26" height="26" rx="1.5"/><rect x="38" y="68" width="26" height="26" rx="1.5"/><rect x="68" y="68" width="26" height="26" rx="1.5"/></g>
<path d="M8 66 L66 66" fill="none" stroke="{WATER}" stroke-width="3.2"/>
<g transform="rotate(-38 70 50)">
<rect x="62" y="30" width="18" height="34" rx="5" fill="{SAGE}"/>
<rect x="66" y="22" width="10" height="9" rx="2" fill="{DSAGE}"/>
<circle cx="71" cy="18" r="5" fill="{W}"/></g>
{drop(20, 44, 0.7)}{drop(50, 76, 0.6)}
'''

I["Roof Shingles"] = f'''
<path d="M0 6 L100 6 L100 56 L0 56 Z" fill="{DBRICK}"/>
<path d="M0 20 L100 20 M0 34 L100 34 M0 48 L100 48" fill="none" stroke-width="1.8"/>
<path d="M16 6 L16 20 M40 6 L40 20 M64 6 L64 20 M88 6 L88 20 M28 20 L28 34 M52 20 L52 34 M76 20 L76 34 M16 34 L16 48 M40 34 L40 48 M64 34 L64 48 M88 34 L88 48" fill="none" stroke-width="1.8"/>
<path d="M52 20 L76 20 L80 38 L56 40 Z" fill="{BRICK}"/>
<rect x="12" y="62" width="30" height="20" rx="6" fill="{SLATE}" transform="rotate(-8 27 72)"/>
<rect x="46" y="58" width="30" height="20" rx="6" fill="{SLATE}" transform="rotate(-8 61 68)"/>
<circle cx="24" cy="86" r="13" fill="{INK}"/><circle cx="62" cy="82" r="13" fill="{INK}"/>
<circle cx="24" cy="86" r="8" fill="{LSLATE}"/><circle cx="62" cy="82" r="8" fill="{LSLATE}"/>
<rect x="38" y="70" width="12" height="8" fill="{SLATE}"/>
{hilite("M20 82 L24 79", 2.2)}{hilite("M58 78 L62 75", 2.2)}
'''

I["Pipe Insulation"] = f'''
{thick("M2 62 L98 62", COPPER, 10, 15, "butt")}
<rect x="22" y="48" width="62" height="28" rx="4" fill="{STEEL}"/>
<path d="M22 62 L84 62" fill="none" stroke="{DSTEEL}" stroke-width="1.6"/>
<rect x="44" y="47" width="10" height="30" fill="{SLATE}" stroke-width="1.6"/>
<circle cx="24" cy="26" r="15" fill="{SLATE}"/>
<circle cx="24" cy="26" r="6" fill="{W}"/>
<path d="M36 34 L46 48" fill="none" stroke="{SLATE}" stroke-width="5"/>
<g transform="translate(76,24)"><path d="M0 -14 L0 14 M-12 -7 L12 7 M-12 7 L12 -7" fill="none" stroke="{LSLATE}" stroke-width="3.4"/>
<path d="M-3 -11 L0 -8 L3 -11 M-3 11 L0 8 L3 11" fill="none" stroke="{LSLATE}" stroke-width="2"/></g>
'''

I["Tub Caulk"] = f'''
<rect x="0" y="0" width="100" height="56" fill="{PALE}"/>
<path d="M0 18 L100 18 M0 36 L100 36 M24 0 L24 56 M50 0 L50 56 M76 0 L76 56" fill="none" stroke="{LSLATE}" stroke-width="1.8"/>
<rect x="0" y="48" width="100" height="5" fill="{LSLATE}" stroke-width="1.4"/>
<path d="M0 56 L100 56 L100 100 L0 100 Z" fill="{W}"/>
<rect x="0" y="58" width="100" height="5" fill="{LSLATE}" stroke-width="1.4"/>
<path d="M0 55 L64 55" fill="none" stroke="{CREAM}" stroke-width="5"/>
<g transform="rotate(-28 80 64)">
<rect x="66" y="56" width="32" height="16" rx="5" fill="{SAGE}"/>
<path d="M66 60 L58 63 L58 66 L66 68 Z" fill="{SAGE}"/>
<rect x="96" y="56" width="4" height="16" fill="{DSAGE}"/>
<rect x="72" y="60" width="16" height="8" rx="2" fill="{W}"/></g>
'''

I["Outlet Gaskets"] = f'''
<rect x="0" y="0" width="100" height="100" fill="{CREAM}"/>
<rect x="10" y="12" width="44" height="74" rx="4" fill="{W}"/>
<rect x="21" y="24" width="22" height="18" rx="5" fill="{CREAM}"/>
<rect x="21" y="56" width="22" height="18" rx="5" fill="{CREAM}"/>
<path d="M10 20 L54 20 M10 30 L54 30 M10 82 L54 82" fill="none" stroke="{LSTEEL}" stroke-width="1.4"/>
<g transform="rotate(10 72 52)">
<rect x="50" y="16" width="44" height="74" rx="5" fill="{W}"/>
<rect x="61" y="28" width="22" height="18" rx="5" fill="{W}"/>
<rect x="61" y="60" width="22" height="18" rx="5" fill="{W}"/>
<path d="M66 34 L66 40 M78 34 L78 40 M66 66 L66 72 M78 66 L78 72" fill="none" stroke-width="2.4"/>
<circle cx="72" cy="53" r="2.2" fill="{STEEL}"/></g>
<path d="M4 46 Q10 42 4 38" fill="none" stroke="{LSLATE}" stroke-width="3"/>
<path d="M2 36 L12 50" fill="none" stroke="{BRICK}" stroke-width="2.6"/>
'''

I["Weep Holes"] = f'''
<rect x="0" y="0" width="100" height="78" fill="{BRICK}"/>
<path d="M0 13 L100 13 M0 26 L100 26 M0 39 L100 39 M0 52 L100 52 M0 65 L100 65 M20 0 L20 13 M50 0 L50 13 M80 0 L80 13 M8 13 L8 26 M36 13 L36 26 M66 13 L66 26 M94 13 L94 26 M20 26 L20 39 M50 26 L50 39 M80 26 L80 39 M8 39 L8 52 M36 39 L36 52 M66 39 L66 52 M94 39 L94 52" fill="none" stroke="{DBRICK}" stroke-width="1.6"/>
<path d="M0 52 L100 52 M0 65 L100 65 M10 52 L10 65 M44 52 L44 65 M78 52 L78 65" fill="none" stroke="{DBRICK}" stroke-width="1.6"/>
<rect x="24" y="66" width="8" height="12" fill="{INK}"/>
<rect x="60" y="66" width="8" height="12" fill="{INK}"/>
<rect x="0" y="78" width="100" height="22" fill="{STEEL}"/>
{drop(64, 80, 0.7)}{drop(28, 82, 0.6)}
{hilite("M60 70 L60 76", 1.6)}
'''

ICONS = I
