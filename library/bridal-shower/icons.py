"""Bridal Shower theme - icon library.

Drawing style (see theme.json "drawing"): soft flat cartoon clip-art, rounded shapes, a gentle
garden palette (dusty rose, blush, sage, cream, gold, slate blue, warm wood), one shared warm
dark outline added by engine.svgkit.wrap_icon(). Every icon is inner SVG markup on a 100x100
canvas, drawn back to front, using only the palette constants below. People use a range of
skin tones.

To add an icon: I["Name"] = f'''...shapes...'''  then list "Name" in a preset in theme.json.
Keep it readable at 0.6 inch.
"""
import math

ROSE, DROSE, BLUSH, PINK = "#D97B8A", "#B5546A", "#F6CDD3", "#EFA7B2"
SAGE, DSAGE, LSAGE = "#8FB08A", "#5E8463", "#C9DDC4"
CREAM, GOLD, LGOLD, AMBER = "#FBF3E4", "#E3B04B", "#F6DE97", "#E9894A"
SLATE, LSLATE, PALE = "#5C7A99", "#A9C1D9", "#E6EEF5"
WOOD, DWOOD, LWOOD = "#B07A4F", "#7A5233", "#D9AE7E"
SKIN, SKIN2, SKIN3 = "#F3C9A5", "#C68B5E", "#8A5A3B"
GRAY, W, INK, DARK = "#B4B6C2", "#FFFFFF", "#3B3035", "#5A4A50"


def thick(d, fill, w=5, ow=9, cap="round"):
    """Thick line: dark outline pass, then the colour on top."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{ow}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>')


def hilite(d, w=3):
    return f'<path d="{d}" fill="none" stroke="{W}" stroke-width="{w}" stroke-linecap="round"/>'


def eye(x, y, r=2.2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}" stroke="none"/>'


def shut_eye(x, y, r=2.6):
    """A happy closed eye (upside-down U)."""
    return f'<path d="M{x - r} {y + 1} Q{x} {y - r} {x + r} {y + 1}" fill="none" stroke-width="1.6"/>'


def heart(x, y, s=1.0, fill=ROSE, sw=None):
    """Heart centred on (x, y); s=1 is about 20 wide."""
    w = f' stroke-width="{sw}"' if sw else ""
    return (f'<path transform="translate({x},{y}) scale({s})" '
            f'd="M0 9 C-12 0 -12 -10 -5 -10 C-2 -10 0 -7 0 -5 C0 -7 2 -10 5 -10 C12 -10 12 0 0 9 Z" fill="{fill}"{w}/>')


def flame(x, base, h=16, w=6):
    return (f'<path d="M{x} {base} Q{x - w * 1.6} {base - h * 0.45} {x} {base - h} Q{x + w * 1.6} {base - h * 0.45} {x} {base} Z" fill="{AMBER}"/>'
            f'<path d="M{x} {base - 1} Q{x - w * 0.7} {base - h * 0.35} {x} {base - h * 0.62} Q{x + w * 0.7} {base - h * 0.35} {x} {base - 1} Z" fill="{LGOLD}" stroke="none"/>')


def leaf(x, y, ln, ang, fill=SAGE, wd=None):
    """Leaf with its base at (x, y), pointing at angle ang (0 = up)."""
    wd = wd or ln * 0.38
    return (f'<g transform="translate({x},{y}) rotate({ang})">'
            f'<path d="M0 0 Q{wd} {-ln / 2} 0 {-ln} Q{-wd} {-ln / 2} 0 0 Z" fill="{fill}"/>'
            f'<path d="M0 -2 L0 {-ln * 0.8}" fill="none" stroke-width="1.3"/></g>')


def rose_bloom(x, y, r, fill=ROSE):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
            f'<path d="M{x - r * 0.15} {y + r * 0.1} a{r * 0.3} {r * 0.3} 0 1 1 {r * 0.3} {r * 0.2} '
            f'M{x - r * 0.55} {y + r * 0.2} Q{x} {y + r * 0.85} {x + r * 0.6} {y + r * 0.05}" fill="none" stroke-width="1.5"/>')


def bow(x, y, s=1.0, fill=ROSE):
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<path d="M-1 1 L-9 16 L-4 14 L-1 18 Z M1 1 L9 16 L4 14 L1 18 Z" fill="{fill}"/>'
            f'<path d="M0 0 C-12 -12 -20 -4 -17 3 C-14 9 -5 4 0 0 Z M0 0 C12 -12 20 -4 17 3 C14 9 5 4 0 0 Z" fill="{fill}"/>'
            f'<circle cx="0" cy="0" r="3.8" fill="{fill}"/></g>')


def person(x, top, s, shirt, skin, hair, long_hair=False):
    """Head-and-shoulders figure: head top at `top`, centred on x."""
    hr = 9 * s
    hy = top + hr
    by = hy + hr - 1
    out = ""
    if long_hair:
        out += f'<path d="M{x - hr - 1.5 * s:.1f} {hy + 9 * s:.1f} Q{x - hr - 3 * s:.1f} {hy - 4 * s:.1f} {x:.1f} {top - 1 * s:.1f} Q{x + hr + 3 * s:.1f} {hy - 4 * s:.1f} {x + hr + 1.5 * s:.1f} {hy + 9 * s:.1f} Z" fill="{hair}"/>'
    out += (f'<path d="M{x - 15 * s:.1f} {by + 22 * s:.1f} Q{x - 15 * s:.1f} {by + 2 * s:.1f} {x:.1f} {by:.1f} Q{x + 15 * s:.1f} {by + 2 * s:.1f} {x + 15 * s:.1f} {by + 22 * s:.1f} Z" fill="{shirt}"/>'
            f'<circle cx="{x}" cy="{hy:.1f}" r="{hr:.1f}" fill="{skin}"/>'
            f'<path d="M{x - hr:.1f} {hy:.1f} Q{x - hr:.1f} {top - 2 * s:.1f} {x:.1f} {top - 1 * s:.1f} Q{x + hr:.1f} {top - 2 * s:.1f} {x + hr:.1f} {hy:.1f} Q{x:.1f} {hy - hr * 0.7:.1f} {x - hr:.1f} {hy:.1f} Z" fill="{hair}"/>'
            f'{eye(x - 3 * s, hy + 1, 1.4 * s)}{eye(x + 3 * s, hy + 1, 1.4 * s)}'
            f'<path d="M{x - 3 * s:.1f} {hy + 4.5 * s:.1f} Q{x:.1f} {hy + 7 * s:.1f} {x + 3 * s:.1f} {hy + 4.5 * s:.1f}" fill="none" stroke-width="1.3"/>')
    return out


def hand(flip=False, skin=SKIN, sleeve=SAGE):
    """An open hand, palm up, reaching in from the left (or right if flip), fingers curled up."""
    g = ('<path d="M-2 66 L16 62 L20 86 L-2 92 Z" fill="{c}"/>'
         '<path d="M14 64 Q26 60 42 62 Q48 54 52 58 Q56 64 52 74 Q48 86 34 87 Q24 88 18 86 Z" fill="{s}"/>'
         '<path d="M46 62 Q51 66 50 72 M42 64 Q47 70 46 78" fill="none" stroke-width="1.4"/>'
         '<path d="M24 63 Q26 50 34 48 Q38 50 36 56 Q34 60 32 63" fill="{s}"/>').format(s=skin, c=sleeve)
    return f'<g transform="translate(100,0) scale(-1,1)">{g}</g>' if flip else g


I = {}

# ---------------------------------------------------------------- love & promise
I["Rings"] = f'''
{thick("M58 62 A20 20 0 1 1 18 62 A20 20 0 1 1 58 62", GOLD, 6, 11)}
{thick("M82 62 A20 20 0 1 1 42 62 A20 20 0 1 1 82 62", GOLD, 6, 11)}
{thick("M57.7 65.5 A20 20 0 0 1 48 79.3", GOLD, 6, 11, "butt")}
<rect x="56" y="36" width="12" height="7" rx="1.5" fill="{GOLD}"/>
<path d="M53 30 L71 30 L75 35 L62 46 L49 35 Z" fill="{PALE}"/>
<path d="M49 35 L75 35 M58 30 L62 46 L66 30" fill="none" stroke-width="1.3"/>
{hilite("M24 52 Q28 46 34 44", 2.5)}
<path d="M80 18 l0 8 M76 22 l8 0 M20 22 l0 6 M17 25 l6 0" fill="none" stroke="{GOLD}" stroke-width="2.6"/>
'''

I["Love Letter"] = f'''
<rect x="10" y="26" width="80" height="54" rx="4" fill="{CREAM}"/>
<path d="M10 80 L40 54 M90 80 L60 54" fill="none" stroke-width="1.6"/>
<path d="M12 28 L50 58 L88 28 Z" fill="{BLUSH}"/>
{heart(50, 58, 1.0, ROSE)}
<path d="M22 70 L32 70 M68 70 L78 70" fill="none" stroke="{PINK}" stroke-width="2"/>
'''

I["Dove"] = f'''<g transform="translate(-2,2)">
<path d="M88 53 Q88 62 84 68 M84 60 Q90 64 92 70" fill="none" stroke="{DSAGE}" stroke-width="2.2"/>
{leaf(87, 59, 17, 120, SAGE, 9)}{leaf(85, 66, 16, 235, SAGE, 9)}{leaf(90, 70, 15, 170, LSAGE, 8)}
<path d="M26 60 L6 50 L9 61 L4 72 L26 66 Z" fill="{PALE}"/>
<path d="M22 60 Q30 44 52 46 Q64 38 74 42 Q82 45 84 51 L78 55 Q70 68 50 70 Q32 72 22 60 Z" fill="{W}"/>
<path d="M83 49 L92 51 L83 54 Z" fill="{GOLD}"/>
<path d="M42 52 Q34 22 56 8 Q58 30 66 46 Q54 54 42 52 Z" fill="{PALE}"/>
<path d="M48 44 Q46 32 52 22 M55 46 Q54 34 58 26" fill="none" stroke-width="1.4"/>
{eye(76, 47)}</g>
'''

I["Unity Candle"] = f'''
<rect x="15" y="52" width="10" height="36" rx="2" fill="{CREAM}"/>
<rect x="75" y="52" width="10" height="36" rx="2" fill="{CREAM}"/>
<rect x="36" y="38" width="28" height="50" rx="3" fill="{CREAM}"/>
<rect x="36" y="58" width="28" height="8" fill="{BLUSH}"/>
{heart(50, 62, 0.42, ROSE, 1.2)}
<path d="M20 52 L20 47 M80 52 L80 47 M50 38 L50 32" fill="none" stroke-width="2"/>
{flame(20, 47, 14, 4.5)}{flame(80, 47, 14, 4.5)}{flame(50, 32, 20, 6.5)}
<rect x="8" y="86" width="84" height="8" rx="3" fill="{GOLD}"/>
'''

def _strand(phase, col):
    pts = " ".join(f"{50 + 15 * math.sin(y / 7.5 + phase):.1f},{y}" for y in range(16, 87, 2))
    return thick("M" + pts.replace(" ", " L"), col, 6, 10.5)


_braid = [_strand(0, ROSE), _strand(2.09, SAGE), _strand(4.19, GOLD)]
# weave: redraw short pieces of the first strands on top so the three cross over and under
for _y0, _ph, _col in ((26, 0, ROSE), (46, 2.09, SAGE), (66, 4.19, GOLD), (36, 4.19, GOLD), (56, 0, ROSE), (76, 2.09, SAGE)):
    _pts = " L".join(f"{50 + 15 * math.sin(y / 7.5 + _ph):.1f},{y}" for y in range(_y0, _y0 + 7, 2))
    _braid.append(thick("M" + _pts, _col, 6, 10.5, "butt"))
I["Three-Strand Cord"] = f'''
<path d="M44 90 L40 99 M50 90 L50 100 M56 90 L60 99" fill="none" stroke-width="2.4"/>
{"".join(_braid)}
<rect x="40" y="8" width="20" height="8" rx="3" fill="{GOLD}"/>
<rect x="40" y="84" width="20" height="8" rx="3" fill="{GOLD}"/>
'''

I["Anchor"] = f'''
{thick("M50 12 m-8 0 a8 8 0 1 0 16 0 a8 8 0 1 0 -16 0", SLATE, 5, 10)}
<rect x="45" y="20" width="10" height="66" rx="3" fill="{SLATE}"/>
<rect x="28" y="30" width="44" height="9" rx="4" fill="{SLATE}"/>
{thick("M20 64 Q24 88 50 89 Q76 88 80 64", SLATE, 6, 11)}
<path d="M12 68 L20 52 L29 67 Z M71 67 L80 52 L88 68 Z" fill="{SLATE}"/>
<path d="M45 44 Q36 52 46 58 Q56 64 54 72 Q52 78 45 80" fill="none" stroke="{INK}" stroke-width="5"/>
<path d="M45 44 Q36 52 46 58 Q56 64 54 72 Q52 78 45 80" fill="none" stroke="{LWOOD}" stroke-width="2.6"/>
{heart(50, 12, 0.32, ROSE, 1)}
'''

I["Compass"] = f'''
<rect x="44" y="4" width="12" height="9" rx="3" fill="{GOLD}"/>
<circle cx="50" cy="54" r="41" fill="{GOLD}"/>
<circle cx="50" cy="54" r="33" fill="{CREAM}"/>
<path d="M50 24 L50 29 M50 79 L50 84 M20 54 L25 54 M75 54 L80 54" fill="none" stroke-width="2"/>
<path d="M50 26 L59 54 L41 54 Z" fill="{ROSE}"/>
<path d="M50 82 L59 54 L41 54 Z" fill="{SLATE}"/>
<circle cx="50" cy="54" r="4" fill="{GOLD}"/>
{hilite("M24 40 Q28 30 36 25", 2.5)}
'''

I["Bouquet"] = f'''
{leaf(40, 52, 26, -60)}{leaf(60, 52, 26, 60)}{leaf(48, 48, 22, -20, DSAGE)}
<path d="M40 60 L46 94 M50 58 L50 96 M60 60 L54 94" fill="none" stroke="{DSAGE}" stroke-width="3"/>
{rose_bloom(34, 36, 13, ROSE)}{rose_bloom(66, 36, 13, PINK)}{rose_bloom(50, 22, 12, W)}{rose_bloom(50, 46, 12, BLUSH)}
<path d="M40 64 L60 64 L57 90 L43 90 Z" fill="{CREAM}"/>
{bow(50, 66, 0.95, ROSE)}
'''

# ---------------------------------------------------------------- home together
I["House Key"] = f'''
<g transform="rotate(-28 50 50)">
<rect x="40" y="45" width="50" height="10" rx="3" fill="{GOLD}"/>
<rect x="72" y="53" width="7" height="12" fill="{GOLD}"/>
<rect x="82" y="53" width="7" height="16" fill="{GOLD}"/>
<path d="M26 72 C2 56 2 30 16 28 C22 27 26 31 26 36 C26 31 30 27 36 28 C50 30 50 56 26 72 Z" fill="{GOLD}"/>
<path d="M26 58 C16 50 15 40 21 40 C24 40 26 42 26 45 C26 42 28 40 31 40 C37 40 36 50 26 58 Z" fill="{CREAM}"/>
{hilite("M45 48 L66 48", 2.2)}
</g>
'''

I["Welcome Mat"] = f'''
<rect x="28" y="6" width="44" height="50" fill="{CREAM}"/>
<rect x="32" y="10" width="36" height="46" rx="2" fill="{SAGE}"/>
<rect x="37" y="15" width="26" height="14" rx="2" fill="{LSAGE}"/>
<rect x="37" y="34" width="26" height="17" rx="2" fill="{LSAGE}"/>
<circle cx="62" cy="38" r="2.6" fill="{GOLD}"/>
<path d="M6 88 L20 56 L80 56 L94 88 Z" fill="{LWOOD}"/>
<path d="M15 82 L25 61 L75 61 L85 82 Z" fill="none" stroke="{WOOD}" stroke-width="2.4"/>
{heart(50, 71, 0.75, ROSE, 1.5)}
<path d="M10 88 l-1 6 M22 88 l-1 6 M34 88 l0 6 M46 88 l0 6 M58 88 l0 6 M70 88 l1 6 M82 88 l1 6 M92 88 l1 6" fill="none" stroke-width="2"/>
'''

I["Kitchen Table"] = f'''
<rect x="4" y="34" width="7" height="58" rx="2" fill="{DWOOD}"/>
<rect x="4" y="62" width="22" height="6" rx="2" fill="{DWOOD}"/>
<rect x="89" y="34" width="7" height="58" rx="2" fill="{DWOOD}"/>
<rect x="74" y="62" width="22" height="6" rx="2" fill="{DWOOD}"/>
<rect x="22" y="56" width="7" height="36" rx="2" fill="{WOOD}"/>
<rect x="71" y="56" width="7" height="36" rx="2" fill="{WOOD}"/>
<rect x="14" y="48" width="72" height="10" rx="3" fill="{WOOD}"/>
<path d="M30 48 L32 24 L46 24 L48 48 Z" fill="{PALE}"/>
<path d="M34 24 L33 14 M39 24 L39 10 M44 24 L45 14" fill="none" stroke="{DSAGE}" stroke-width="2"/>
{rose_bloom(33, 13, 5, ROSE)}{rose_bloom(39, 9, 5, GOLD)}{rose_bloom(45, 13, 5, PINK)}
<path d="M56 36 L72 36 L70 48 L58 48 Z" fill="{BLUSH}"/>
<path d="M72 39 Q78 40 77 44 Q76 47 71 46" fill="none" stroke-width="2"/>
<path d="M61 30 Q59 26 62 22 M67 30 Q65 26 68 22" fill="none" stroke="{GRAY}" stroke-width="1.8"/>
'''

I["Teapot"] = f'''
<path d="M72 60 Q86 54 90 36 L85 34 Q82 46 72 50 Z" fill="{BLUSH}"/>
{thick("M26 48 Q8 50 12 66 Q15 76 26 74", BLUSH, 5, 10)}
<ellipse cx="50" cy="62" rx="27" ry="25" fill="{BLUSH}"/>
<path d="M24 62 Q50 70 76 62" fill="none" stroke="{ROSE}" stroke-width="4"/>
<circle cx="38" cy="54" r="3" fill="{ROSE}"/><circle cx="62" cy="54" r="3" fill="{ROSE}"/><circle cx="50" cy="50" r="3" fill="{SAGE}"/>
<ellipse cx="50" cy="38" rx="18" ry="5" fill="{ROSE}"/>
<path d="M38 37 Q40 26 50 26 Q60 26 62 37 Z" fill="{BLUSH}"/>
<circle cx="50" cy="23" r="4" fill="{ROSE}"/>
<ellipse cx="50" cy="87" rx="20" ry="4" fill="{ROSE}"/>
{hilite("M32 66 Q32 74 38 79", 2.6)}
'''

I["Houseplant"] = f'''
{leaf(50, 58, 40, -45, SAGE, 15)}{leaf(50, 58, 40, 45, SAGE, 15)}{leaf(50, 58, 44, 0, DSAGE, 15)}
{leaf(50, 58, 30, -80, DSAGE, 11)}{leaf(50, 58, 30, 80, DSAGE, 11)}
<path d="M30 62 L70 62 L64 94 L36 94 Z" fill="{AMBER}"/>
<rect x="26" y="56" width="48" height="10" rx="3" fill="{AMBER}"/>
<path d="M40 76 L60 76" fill="none" stroke="{W}" stroke-width="2.4"/>
'''

I["Mailbox"] = f'''
<rect x="44" y="56" width="12" height="40" rx="2" fill="{WOOD}"/>
<path d="M28 96 L72 96" fill="none" stroke="{DSAGE}" stroke-width="4"/>
<path d="M14 60 L14 36 Q14 20 30 20 L72 20 Q88 20 88 36 L88 60 Z" fill="{SLATE}"/>
<path d="M14 60 L14 36 Q14 20 30 20 Q46 20 46 36 L46 60 Z" fill="{LSLATE}"/>
<circle cx="30" cy="44" r="3" fill="{GOLD}"/>
{heart(67, 41, 0.75, ROSE, 1.5)}
<rect x="80" y="30" width="5" height="28" fill="{GRAY}"/>
<path d="M85 30 L97 30 L97 41 L85 41 Z" fill="{ROSE}"/>
'''

I["Fireplace"] = f'''
<rect x="12" y="26" width="76" height="68" fill="{BLUSH}"/>
<path d="M12 44 L30 44 M70 44 L88 44 M20 56 L30 56 M70 56 L80 56 M12 68 L30 68 M70 68 L88 68 M20 80 L30 80 M70 80 L80 80" fill="none" stroke="{ROSE}" stroke-width="1.6"/>
<path d="M30 94 L30 58 Q30 42 50 42 Q70 42 70 58 L70 94 Z" fill="{DARK}"/>
<path d="M36 90 L64 84 M36 84 L64 90" fill="none" stroke="{INK}" stroke-width="7"/>
<path d="M36 90 L64 84 M36 84 L64 90" fill="none" stroke="{WOOD}" stroke-width="4"/>
<path d="M50 84 Q34 74 42 62 Q44 70 48 70 Q44 58 52 50 Q54 62 60 66 Q62 60 60 56 Q68 70 50 84 Z" fill="{AMBER}"/>
<path d="M50 82 Q44 76 47 70 Q50 74 52 72 Q56 76 50 82 Z" fill="{LGOLD}"/>
<rect x="6" y="20" width="88" height="9" rx="2" fill="{WOOD}"/>
<rect x="24" y="8" width="6" height="12" fill="{CREAM}"/>{flame(27, 8, 7, 2.5)}
<rect x="62" y="6" width="16" height="14" rx="1" fill="{GOLD}"/><rect x="65" y="9" width="10" height="8" fill="{PALE}"/>
'''

I["Birdhouse"] = f'''
<rect x="45" y="76" width="10" height="22" fill="{WOOD}"/>
<rect x="28" y="36" width="44" height="44" rx="2" fill="{SAGE}"/>
<path d="M18 42 L50 12 L82 42 L76 46 L50 22 L24 46 Z" fill="{ROSE}"/>
<circle cx="50" cy="52" r="8" fill="{DARK}"/>
<path d="M50 66 L50 72" fill="none" stroke="{DWOOD}" stroke-width="3"/>
<path d="M44 72 L56 72" fill="none" stroke="{DWOOD}" stroke-width="3"/>
{heart(50, 36, 0.32, CREAM, 1)}
<path d="M80 12 Q74 8 70 12 Q74 13 74 16 Z" fill="{SLATE}"/>
'''

# ---------------------------------------------------------------- support circle
I["Open Door"] = f'''
<path d="M14 98 L26 86 L74 86 L86 98 Z" fill="{LGOLD}"/>
<rect x="20" y="8" width="60" height="80" rx="2" fill="{WOOD}"/>
<rect x="26" y="14" width="48" height="72" fill="{LGOLD}"/>
<path d="M30 86 L30 18 L36 20 L36 86 Z" fill="#FFF6DA" stroke="none"/>
<path d="M74 14 L58 20 L58 90 L74 86 Z" fill="{ROSE}"/>
<path d="M62 30 L70 27 L70 46 L62 48 Z M62 56 L70 54 L70 76 L62 78 Z" fill="{PINK}"/>
<circle cx="61" cy="54" r="2.4" fill="{GOLD}"/>
{heart(42, 50, 0.85, ROSE, 1.5)}
'''

I["Hug"] = f'''
<path d="M8 98 Q8 64 34 58 L52 62 L52 98 Z" fill="{SAGE}"/>
<path d="M92 98 Q92 64 66 58 L48 62 L48 98 Z" fill="{ROSE}"/>
<circle cx="37" cy="40" r="14" fill="{SKIN3}"/>
<path d="M23 40 Q22 22 37 24 Q52 24 51 38 Q44 30 23 40 Z" fill="{INK}"/>
<path d="M78 40 Q82 18 64 22 Q46 22 47 44 Q48 58 46 64 L52 60 Q54 40 62 32 Q72 34 76 58 Z" fill="{DWOOD}"/>
<circle cx="62" cy="40" r="14" fill="{SKIN}"/>
<path d="M48 38 Q50 24 62 24 Q75 24 76 38 Q66 30 48 38 Z" fill="{DWOOD}"/>
{shut_eye(32, 42)}{shut_eye(57, 42)}{shut_eye(67, 42)}
<path d="M30 49 Q34 52 38 49 M59 49 Q63 52 67 49" fill="none" stroke-width="1.4"/>
{thick("M20 72 Q40 86 74 74", SKIN3, 7, 11)}
{thick("M82 80 Q62 92 34 82", SKIN, 7, 11)}
{heart(50, 12, 0.6, PINK, 1.4)}
'''

I["Umbrella"] = f'''
<path d="M20 10 l-3 6 M36 4 l-3 6 M64 4 l-3 6 M82 10 l-3 6" fill="none" stroke="{LSLATE}" stroke-width="3"/>
<path d="M50 44 L50 82 Q50 92 41 92 Q34 92 34 84" fill="none" stroke="{INK}" stroke-width="7"/>
<path d="M50 44 L50 82 Q50 92 41 92 Q34 92 34 84" fill="none" stroke="{DWOOD}" stroke-width="3.5"/>
<path d="M6 50 Q8 18 50 16 Q92 18 94 50 Q86 44 78 50 Q72 44 64 50 Q57 44 50 50 Q43 44 36 50 Q28 44 22 50 Q14 44 6 50 Z" fill="{SLATE}"/>
<path d="M50 16 Q36 26 36 50 Q43 44 50 50 Q57 44 64 50 Q64 26 50 16 Z" fill="{ROSE}"/>
<path d="M50 16 Q24 22 22 50 M50 16 Q76 22 78 50" fill="none" stroke-width="1.5"/>
<circle cx="50" cy="14" r="3" fill="{GOLD}"/>
{heart(62, 72, 0.55, PINK, 1.3)}
'''

I["Lantern"] = f'''
<circle cx="50" cy="54" r="40" fill="#FCF1CF" stroke="none"/>
{thick("M40 16 Q40 4 50 4 Q60 4 60 16", DARK, 3.5, 7.5)}
<path d="M34 26 L66 26 L58 14 L42 14 Z" fill="{DARK}"/>
<rect x="32" y="26" width="36" height="52" rx="3" fill="#FFF6D6"/>
<path d="M44 26 L44 78 M56 26 L56 78" fill="none" stroke="{DARK}" stroke-width="2.2"/>
<rect x="46" y="60" width="8" height="12" fill="{CREAM}"/>
{flame(50, 59, 18, 5)}
<rect x="28" y="76" width="44" height="12" rx="3" fill="{DARK}"/>
'''

I["Toolbox"] = f'''
<path d="M30 46 L26 12" fill="none" stroke="{INK}" stroke-width="9"/>
<path d="M30 46 L26 12" fill="none" stroke="{WOOD}" stroke-width="5"/>
<rect x="12" y="6" width="26" height="10" rx="2" fill="{GRAY}" transform="rotate(-8 25 11)"/>
<path d="M66 46 L72 18" fill="none" stroke="{INK}" stroke-width="9"/>
<path d="M66 46 L72 18" fill="none" stroke="{GRAY}" stroke-width="5"/>
<path d="M72 18 m-8 -2 a8 8 0 1 0 16 0 l-5 0 l0 5 l-6 0 l0 -5 Z" fill="{GRAY}"/>
{thick("M36 44 L36 34 L64 34 L64 44", DARK, 4, 8)}
<rect x="10" y="44" width="80" height="44" rx="4" fill="{SLATE}"/>
<rect x="10" y="44" width="80" height="12" rx="3" fill="{LSLATE}"/>
<rect x="44" y="52" width="12" height="9" rx="2" fill="{GOLD}"/>
{heart(50, 74, 0.6, ROSE, 1.3)}
'''

I["Telephone"] = f'''
<path d="M84 76 Q96 80 92 90 Q88 98 78 94" fill="none" stroke-width="2"/>
<path d="M16 86 L26 50 L74 50 L84 86 Z" fill="{ROSE}"/>
<circle cx="50" cy="68" r="14" fill="{CREAM}"/>
<circle cx="50" cy="58" r="2.4" fill="{ROSE}"/><circle cx="59" cy="62" r="2.4" fill="{ROSE}"/><circle cx="60" cy="72" r="2.4" fill="{ROSE}"/>
<circle cx="41" cy="62" r="2.4" fill="{ROSE}"/><circle cx="40" cy="72" r="2.4" fill="{ROSE}"/><circle cx="50" cy="78" r="2.4" fill="{ROSE}"/>
<circle cx="50" cy="68" r="3.5" fill="{GOLD}"/>
<path d="M10 42 Q10 24 26 24 L74 24 Q90 24 90 42 L78 46 L74 36 L26 36 L22 46 Z" fill="{DROSE}"/>
{heart(50, 12, 0.55, PINK, 1.3)}
'''

I["Helping Hands"] = f'''
{heart(50, 42, 1.75, ROSE, 2)}
{hilite("M38 32 Q36 37 39 42", 2.6)}
<path d="M20 22 l0 7 M16.5 25.5 l7 0 M80 18 l0 7 M76.5 21.5 l7 0" fill="none" stroke="{GOLD}" stroke-width="2.4"/>
<g transform="translate(-7,0)">{hand(False, SKIN2, SAGE)}</g>
<g transform="translate(7,0)">{hand(True, SKIN, SLATE)}</g>
'''

I["Advice Cards"] = f'''
<rect x="12" y="24" width="56" height="40" rx="3" fill="{BLUSH}" transform="rotate(-14 40 44)"/>
<rect x="22" y="30" width="56" height="40" rx="3" fill="{LSAGE}" transform="rotate(-4 50 50)"/>
<rect x="26" y="40" width="60" height="42" rx="3" fill="{CREAM}" transform="rotate(6 56 61)"/>
<g transform="rotate(6 56 61)">
<path d="M34 52 L64 52 M34 61 L76 61 M34 70 L70 70" fill="none" stroke="{SLATE}" stroke-width="2"/>
{heart(74, 51, 0.42, ROSE, 1)}
</g>
<path d="M10 92 L44 76 L48 80 L14 96 Z" fill="{GOLD}"/>
<path d="M44 76 L52 76 L48 80 Z" fill="{DWOOD}"/>
'''

# ---------------------------------------------------------------- family & roots
I["Family Tree"] = f'''
<path d="M44 92 L46 62 L54 62 L56 92 Z" fill="{WOOD}"/>
<path d="M44 90 Q34 92 24 98 M56 90 Q66 92 76 98 M48 92 L44 99 M52 92 L56 99" fill="none" stroke="{INK}" stroke-width="5.5"/>
<path d="M44 90 Q34 92 24 98 M56 90 Q66 92 76 98 M48 92 L44 99 M52 92 L56 99" fill="none" stroke="{WOOD}" stroke-width="2.5"/>
<path d="M50 66 L36 54 M50 64 L64 52" fill="none" stroke="{INK}" stroke-width="6"/>
<path d="M50 66 L36 54 M50 64 L64 52" fill="none" stroke="{WOOD}" stroke-width="3"/>
<path d="M22 58 Q6 54 10 38 Q8 22 24 20 Q30 6 48 8 Q66 4 74 18 Q92 20 90 38 Q96 54 78 58 Q66 66 50 60 Q34 66 22 58 Z" fill="{SAGE}"/>
{heart(30, 36, 0.55, ROSE, 1.3)}{heart(52, 24, 0.55, GOLD, 1.3)}{heart(72, 38, 0.55, PINK, 1.3)}
{heart(44, 46, 0.5, CREAM, 1.3)}{heart(62, 52, 0.45, ROSE, 1.2)}
'''

_q = []
_qc = [ROSE, CREAM, SAGE, BLUSH, GOLD, LSLATE, CREAM, PINK, LSAGE, ROSE, CREAM, LGOLD, BLUSH, SAGE, CREAM, LSLATE]
for _r in range(4):
    for _c in range(4):
        _q.append(f'<rect x="{14 + _c * 18}" y="{14 + _r * 18}" width="18" height="18" fill="{_qc[_r * 4 + _c]}" stroke-width="1.4"/>')
I["Heirloom Quilt"] = f'''
<g transform="rotate(-6 50 50)">
<rect x="10" y="10" width="80" height="80" rx="3" fill="{ROSE}"/>
{"".join(_q)}
{heart(50, 50, 0.7, DROSE, 1.3)}
<path d="M14 14 L86 14 L86 86 L14 86 Z" fill="none" stroke="{W}" stroke-width="1.3"/>
<path d="M90 64 L90 90 L64 90 Z" fill="{BLUSH}"/>
</g>
'''

I["Family Photo"] = f'''
<rect x="12" y="10" width="76" height="80" rx="3" fill="{GOLD}"/>
<rect x="21" y="19" width="58" height="62" fill="{PALE}"/>
<path d="M21 66 Q50 58 79 66 L79 81 L21 81 Z" fill="{LSAGE}" stroke="none"/>
{person(36, 32, 0.9, SLATE, SKIN2, INK)}
{person(64, 30, 0.9, ROSE, SKIN, WOOD, True)}
{person(50, 50, 0.62, GOLD, SKIN2, DWOOD)}
<rect x="21" y="19" width="58" height="62" fill="none"/>
<path d="M40 90 L34 99 M60 90 L66 99" fill="none" stroke="{DWOOD}" stroke-width="3"/>
'''

I["Recipe Box"] = f'''
<path d="M18 50 L22 18 L82 18 L82 50 Z" fill="{DWOOD}"/>
<rect x="28" y="30" width="46" height="28" rx="2" fill="{CREAM}" transform="rotate(-4 51 44)"/>
<path d="M34 38 L62 36 M34 45 L66 43" fill="none" stroke="{ROSE}" stroke-width="1.8"/>
<rect x="24" y="38" width="48" height="24" rx="2" fill="{PALE}" transform="rotate(3 48 50)"/>
<rect x="12" y="50" width="76" height="40" rx="3" fill="{WOOD}"/>
<rect x="12" y="50" width="76" height="6" fill="{DWOOD}"/>
{heart(50, 72, 0.9, ROSE, 1.5)}
<rect x="44" y="84" width="12" height="4" rx="1" fill="{GOLD}"/>
'''

I["Rocking Chair"] = f'''
{thick("M10 82 Q50 100 92 80", DWOOD, 5, 10)}
<path d="M30 63 L36 63 L32 88 L26 88 Z M72 63 L78 63 L76 90 L70 90 Z" fill="{WOOD}"/>
<path d="M22 10 L32 10 L38 64 L28 64 Z" fill="{WOOD}"/>
<path d="M28 18 L32 60 M34 16 L36 60" fill="none" stroke-width="1.4"/>
<rect x="26" y="56" width="56" height="9" rx="2" fill="{WOOD}"/>
<rect x="34" y="50" width="44" height="7" rx="3" fill="{BLUSH}"/>
<rect x="72" y="38" width="6" height="18" fill="{WOOD}"/>
<rect x="32" y="34" width="50" height="7" rx="3" fill="{WOOD}"/>
<path d="M20 12 Q16 34 26 52 L40 54 Q34 34 38 12 Z" fill="{SAGE}"/>
<path d="M22 22 L37 22 M22 32 L36 32 M24 42 L37 42" fill="none" stroke="{W}" stroke-width="1.5"/>
'''

_pearls = []
for _i in range(15):
    _t = _i / 14
    _x = 16 + 68 * _t
    _y = 26 + 56 * (1 - (2 * _t - 1) ** 2)
    _pearls.append(f'<circle cx="{_x:.1f}" cy="{_y:.1f}" r="5.2" fill="{W}" stroke-width="1.6"/>'
                   f'<circle cx="{_x - 1.6:.1f}" cy="{_y - 1.6:.1f}" r="1.4" fill="{PALE}" stroke="none"/>')
I["Pearls"] = f'''
<rect x="6" y="10" width="88" height="84" rx="12" fill="{BLUSH}"/>
<rect x="12" y="16" width="76" height="72" rx="9" fill="#F8DCE1" stroke="none"/>
{"".join(_pearls)}
<rect x="10" y="18" width="12" height="10" rx="2" fill="{GOLD}"/>
<rect x="78" y="18" width="12" height="10" rx="2" fill="{GOLD}"/>
'''

I["Hope Chest"] = f'''
<rect x="14" y="86" width="9" height="8" fill="{DWOOD}"/><rect x="77" y="86" width="9" height="8" fill="{DWOOD}"/>
<rect x="10" y="44" width="80" height="44" rx="3" fill="{WOOD}"/>
<path d="M10 60 L90 60" fill="none" stroke-width="1.4"/>
<path d="M60 44 L66 44 L68 70 Q62 72 58 66 Z" fill="{ROSE}"/>
<path d="M62 48 L64 64" fill="none" stroke="{W}" stroke-width="1.4"/>
<path d="M6 44 L8 30 Q50 22 92 30 L94 44 Z" fill="{DWOOD}"/>
{heart(32, 72, 0.8, LWOOD, 1.5)}
<rect x="44" y="40" width="12" height="14" rx="2" fill="{GOLD}"/>
<circle cx="50" cy="47" r="2" fill="{DARK}" stroke="none"/>
'''

I["Wedding Dress"] = f'''
{thick("M50 14 Q50 6 56 6 Q62 6 61 12", GRAY, 3, 6.5)}
<path d="M50 14 L28 24 L72 24 Z" fill="none" stroke-width="3"/>
<path d="M40 22 L60 22 L58 40 L42 40 Z" fill="{W}"/>
<path d="M40 22 Q44 28 50 26 Q56 28 60 22" fill="none" stroke-width="1.4"/>
<path d="M42 40 L58 40 Q74 66 84 94 Q50 100 16 94 Q26 66 42 40 Z" fill="{W}"/>
<path d="M42 40 L58 40 L58 46 L42 46 Z" fill="{BLUSH}"/>
<path d="M46 50 Q40 72 34 94 M54 50 Q60 72 66 94" fill="none" stroke="{GRAY}" stroke-width="1.5"/>
<path d="M18 92 Q22 88 26 92 Q30 88 34 92 Q38 88 42 92 Q46 88 50 92 Q54 88 58 92 Q62 88 66 92 Q70 88 74 92 Q78 88 82 92" fill="none" stroke="{PINK}" stroke-width="1.8"/>
{rose_bloom(42, 43, 4.5, PINK)}
'''

# ---------------------------------------------------------------- growing together
I["Seedling"] = f'''
{thick("M50 80 Q48 60 50 44", DSAGE, 4.5, 8.5)}
<path d="M50 50 Q30 52 16 36 Q36 24 50 44 Z" fill="{SAGE}"/>
<path d="M50 46 Q70 42 84 22 Q60 18 50 42 Z" fill="{LSAGE}"/>
<path d="M48 46 Q34 42 24 36 M52 42 Q64 34 76 26" fill="none" stroke-width="1.4"/>
<path d="M8 90 Q50 66 92 90 L92 96 L8 96 Z" fill="{WOOD}"/>
<circle cx="30" cy="88" r="2" fill="{DWOOD}" stroke="none"/><circle cx="68" cy="86" r="2" fill="{DWOOD}" stroke="none"/>
<path d="M30 16 l0 7 M26.5 19.5 l7 0 M84 46 l0 6 M81 49 l6 0" fill="none" stroke="{GOLD}" stroke-width="2.4"/>
'''

I["Watering Can"] = f'''
<path d="M72 64 L88 34 L94 38 L78 70 Z" fill="{SAGE}"/>
<path d="M84 30 L96 38 L92 42 L80 34 Z" fill="{DSAGE}"/>
{thick("M28 42 Q18 30 34 26 L64 26 Q78 28 70 42", SAGE, 5, 10)}
<path d="M22 44 L74 44 L70 90 L26 90 Z" fill="{SAGE}"/>
<rect x="20" y="40" width="56" height="8" rx="3" fill="{DSAGE}"/>
{heart(48, 66, 0.9, CREAM, 1.5)}
<path d="M94 50 l-2 6 M88 54 l-2 6 M96 62 l-2 6" fill="none" stroke="{LSLATE}" stroke-width="3"/>
'''

_pet = "".join(f'<ellipse cx="50" cy="22" rx="7" ry="15" transform="rotate({a} 50 40)" fill="{GOLD}"/>' for a in range(0, 360, 30))
I["Sunflower"] = f'''
{thick("M50 52 Q52 76 50 98", DSAGE, 5, 9)}
{leaf(51, 80, 24, -60, SAGE, 9)}{leaf(51, 72, 22, 55, SAGE, 8)}
{_pet}
<circle cx="50" cy="40" r="13" fill="{DWOOD}"/>
<circle cx="46" cy="36" r="1.6" fill="{WOOD}" stroke="none"/><circle cx="54" cy="38" r="1.6" fill="{WOOD}" stroke="none"/>
<circle cx="48" cy="44" r="1.6" fill="{WOOD}" stroke="none"/><circle cx="55" cy="45" r="1.6" fill="{WOOD}" stroke="none"/>
'''

I["Hot Air Balloon"] = f'''
<path d="M42 70 L44 80 M58 70 L56 80" fill="none" stroke-width="1.8"/>
<path d="M50 6 C22 6 14 30 20 46 C26 60 40 64 42 72 L58 72 C60 64 74 60 80 46 C86 30 78 6 50 6 Z" fill="{ROSE}"/>
<path d="M50 6 C36 14 34 46 44 72 L56 72 C66 46 64 14 50 6 Z" fill="{CREAM}"/>
<path d="M50 6 C46 20 46 50 50 72 C54 50 54 20 50 6 Z" fill="{SAGE}"/>
<path d="M20 44 Q50 54 80 44" fill="none" stroke-width="1.5"/>
<rect x="41" y="80" width="18" height="13" rx="2" fill="{WOOD}"/>
<path d="M41 86 L59 86" fill="none" stroke-width="1.4"/>
<path d="M8 22 Q12 16 18 20 Q22 14 28 18 Q32 24 24 26 L10 26 Q4 26 8 22 Z M80 74 Q84 68 90 72 Q96 70 96 78 L82 78 Q76 78 80 74 Z" fill="{W}" stroke="{LSLATE}"/>
'''

I["Tandem Bike"] = f'''
{heart(50, 14, 0.8, ROSE, 1.5)}
{thick("M20 72 m-15 0 a15 15 0 1 0 30 0 a15 15 0 1 0 -30 0", GRAY, 4, 8)}
{thick("M80 72 m-15 0 a15 15 0 1 0 30 0 a15 15 0 1 0 -30 0", GRAY, 4, 8)}
{thick("M20 72 L34 48 L66 48 L80 72 M34 48 L44 72 L60 48 M44 72 L66 48 M34 48 L32 38 M60 48 L58 38 M66 48 L70 36", SLATE, 4, 8)}
<path d="M26 36 L38 36 Q38 40 32 40 Z M52 36 L64 36 Q64 40 58 40 Z" fill="{ROSE}"/>
{thick("M66 34 L76 36", DARK, 3, 6.5)}
<circle cx="20" cy="72" r="3" fill="{SLATE}"/><circle cx="80" cy="72" r="3" fill="{SLATE}"/><circle cx="44" cy="72" r="4" fill="{GOLD}"/>
'''

_checks = "".join(f'<rect x="{x}" y="{y}" width="5" height="5" fill="{W}" stroke="none"/>' for x in (28, 38, 48, 58, 68) for y in (40,))
I["Picnic Basket"] = f'''
{thick("M24 50 Q50 6 76 50", DWOOD, 5, 10)}
<path d="M18 50 Q26 34 38 42 Q48 30 60 42 Q72 32 82 50 Z" fill="{ROSE}"/>
{_checks}
<path d="M12 48 L88 48 L80 90 L20 90 Z" fill="{LWOOD}"/>
<path d="M14 60 L86 60 M17 74 L83 74" fill="none" stroke="{WOOD}" stroke-width="3"/>
<path d="M30 48 L32 90 M50 48 L50 90 M70 48 L68 90" fill="none" stroke="{WOOD}" stroke-width="2"/>
<rect x="10" y="46" width="80" height="7" rx="3" fill="{WOOD}"/>
'''

I["Map"] = f'''
<path d="M8 22 L34 12 L34 82 L8 92 Z" fill="{CREAM}"/>
<path d="M34 12 L66 22 L66 92 L34 82 Z" fill="{LGOLD}"/>
<path d="M66 22 L92 12 L92 82 L66 92 Z" fill="{CREAM}"/>
<path d="M18 76 Q28 60 42 64 Q56 70 56 52 Q56 36 76 38" fill="none" stroke="{ROSE}" stroke-width="2.6"/>
<circle cx="18" cy="76" r="3" fill="{SLATE}"/>
{heart(80, 36, 0.6, ROSE, 1.4)}
<path d="M44 34 L50 24 L56 34 Z M14 44 L20 34 L26 44 Z" fill="{SAGE}"/>
<path d="M72 64 Q78 58 84 64 Q78 70 72 64 Z" fill="{LSLATE}"/>
'''

I["Wedding Cake"] = f'''
<rect x="16" y="88" width="68" height="6" rx="2" fill="{GOLD}"/>
<rect x="18" y="60" width="64" height="28" rx="3" fill="{W}"/>
<rect x="28" y="38" width="44" height="24" rx="3" fill="{W}"/>
<rect x="37" y="20" width="26" height="20" rx="3" fill="{W}"/>
<path d="M18 64 Q22 70 26 64 Q30 70 34 64 Q38 70 42 64 Q46 70 50 64 Q54 70 58 64 Q62 70 66 64 Q70 70 74 64 Q78 70 82 64" fill="none" stroke="{PINK}" stroke-width="2"/>
<path d="M28 42 Q32 47 36 42 Q40 47 44 42 Q48 47 52 42 Q56 47 60 42 Q64 47 68 42 Q70 45 72 42" fill="none" stroke="{PINK}" stroke-width="2"/>
{leaf(62, 82, 10, 60, SAGE, 4)}{leaf(38, 58, 9, -60, SAGE, 4)}
{rose_bloom(70, 78, 6, ROSE)}{rose_bloom(30, 80, 5, BLUSH)}{rose_bloom(64, 54, 5, BLUSH)}{rose_bloom(50, 16, 6.5, ROSE)}
{leaf(44, 16, 9, -70, SAGE, 4)}{leaf(56, 16, 9, 70, SAGE, 4)}
'''

ICONS = I
