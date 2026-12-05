"""Baby Shower theme - icon library (one drawing set for the boy, girl and surprise presets).

Drawing style (see theme.json "drawing"): soft flat cartoon clip-art, rounded shapes, a gentle
nursery palette (sage, cream, butter yellow, sky blue, blush, warm wood), one shared warm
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
SLATE, LSLATE, PALE = "#6A8FB5", "#B5CDE4", "#E8F0F7"
WOOD, DWOOD, LWOOD = "#B07A4F", "#7A5233", "#D9AE7E"
SKIN, SKIN2, SKIN3 = "#F3C9A5", "#C68B5E", "#8A5A3B"
GRAY, W, INK, DARK = "#B4B6C2", "#FFFFFF", "#3B3035", "#5A4A50"
NAVY, RED = "#3F5A7A", "#D2625A"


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

# ---------------------------------------------------------------- shared with the bridal set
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

I["Seedling"] = f'''
{thick("M50 80 Q48 60 50 44", DSAGE, 4.5, 8.5)}
<path d="M50 50 Q30 52 16 36 Q36 24 50 44 Z" fill="{SAGE}"/>
<path d="M50 46 Q70 42 84 22 Q60 18 50 42 Z" fill="{LSAGE}"/>
<path d="M48 46 Q34 42 24 36 M52 42 Q64 34 76 26" fill="none" stroke-width="1.4"/>
<path d="M8 90 Q50 66 92 90 L92 96 L8 96 Z" fill="{WOOD}"/>
<circle cx="30" cy="88" r="2" fill="{DWOOD}" stroke="none"/><circle cx="68" cy="86" r="2" fill="{DWOOD}" stroke="none"/>
<path d="M30 16 l0 7 M26.5 19.5 l7 0 M84 46 l0 6 M81 49 l6 0" fill="none" stroke="{GOLD}" stroke-width="2.4"/>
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

I["Hot Air Balloon"] = f'''
<path d="M42 70 L44 80 M58 70 L56 80" fill="none" stroke-width="1.8"/>
<path d="M50 6 C22 6 14 30 20 46 C26 60 40 64 42 72 L58 72 C60 64 74 60 80 46 C86 30 78 6 50 6 Z" fill="{GOLD}"/>
<path d="M50 6 C36 14 34 46 44 72 L56 72 C66 46 64 14 50 6 Z" fill="{CREAM}"/>
<path d="M50 6 C46 20 46 50 50 72 C54 50 54 20 50 6 Z" fill="{SAGE}"/>
<path d="M20 44 Q50 54 80 44" fill="none" stroke-width="1.5"/>
<rect x="41" y="80" width="18" height="13" rx="2" fill="{WOOD}"/>
<path d="M41 86 L59 86" fill="none" stroke-width="1.4"/>
<path d="M8 22 Q12 16 18 20 Q22 14 28 18 Q32 24 24 26 L10 26 Q4 26 8 22 Z M80 74 Q84 68 90 72 Q96 70 96 78 L82 78 Q76 78 80 74 Z" fill="{W}" stroke="{LSLATE}"/>
'''

# ---------------------------------------------------------------- the village
I["Pillow"] = f'''
<path d="M12 40 Q50 30 88 40 Q94 62 88 84 Q50 92 12 84 Q6 62 12 40 Z" fill="{PALE}"/>
<path d="M12 40 Q4 34 8 30 Q14 32 16 38 M88 40 Q96 34 92 30 Q86 32 84 38 M12 84 Q4 90 8 94 Q14 92 16 86 M88 84 Q96 90 92 94 Q86 92 84 86" fill="{PALE}"/>
<path d="M18 46 Q50 38 82 46 Q86 62 82 78 Q50 84 18 78 Q14 62 18 46 Z" fill="none" stroke="{LSLATE}" stroke-width="1.6"/>
{heart(50, 62, 0.9, BLUSH, 1.5)}
<path d="M56 6 L68 6 L56 20 L68 20 M72 12 L80 12 L72 22 L80 22 M84 20 L90 20 L84 28 L90 28" fill="none" stroke="{SLATE}" stroke-width="2.6"/>
'''

I["Laundry Basket"] = f'''
<path d="M22 40 L50 40 L50 52 L22 52 Z" fill="{LSLATE}"/>
<path d="M44 26 Q50 22 56 26 L76 24 L78 50 L42 50 Z" fill="{BLUSH}"/>
<path d="M48 30 L52 44 M70 28 L72 44" fill="none" stroke-width="1.3"/>
<path d="M26 44 L46 44" fill="none" stroke="{W}" stroke-width="1.8"/>
<path d="M60 36 Q58 46 66 46 Q70 44 68 40 L66 30 Z" fill="{LGOLD}"/>
<path d="M10 48 L90 48 L82 92 L18 92 Z" fill="{LWOOD}"/>
<path d="M14 62 L86 62 M16 76 L84 76" fill="none" stroke="{WOOD}" stroke-width="3"/>
<path d="M30 48 L32 92 M50 48 L50 92 M70 48 L68 92" fill="none" stroke="{WOOD}" stroke-width="2"/>
<rect x="8" y="44" width="84" height="8" rx="3" fill="{WOOD}"/>
<ellipse cx="22" cy="56" rx="6" ry="3" fill="{DARK}"/><ellipse cx="78" cy="56" rx="6" ry="3" fill="{DARK}"/>
'''

I["Night Light"] = f'''
<circle cx="50" cy="44" r="42" fill="#FCF1CF" stroke="none"/>
<rect x="40" y="62" width="20" height="18" fill="{LWOOD}"/>
<path d="M26 92 Q26 78 50 78 Q74 78 74 92 Z" fill="{WOOD}"/>
<path d="M22 64 Q22 22 50 22 Q78 22 78 64 Z" fill="#FFF3C8"/>
<path d="M50 30 l2.5 5 5.5 .8 -4 3.8 1 5.4 -5 -2.6 -5 2.6 1 -5.4 -4 -3.8 5.5 -.8 Z" fill="{GOLD}" stroke-width="1.4"/>
<path d="M36 50 a5 5 0 1 0 6 6 a4 4 0 1 1 -6 -6 Z" fill="{GOLD}" stroke-width="1.4"/>
<circle cx="64" cy="52" r="2.5" fill="{GOLD}" stroke-width="1.2"/><circle cx="56" cy="58" r="1.8" fill="{GOLD}" stroke-width="1"/>
<rect x="20" y="62" width="60" height="5" rx="2" fill="{SAGE}"/>
'''

# ---------------------------------------------------------------- family & roots (new)
I["Storybook"] = f'''
<path d="M8 30 L50 36 L92 30 L92 86 L50 92 L8 86 Z" fill="{SLATE}"/>
<path d="M50 32 Q30 22 12 26 L12 80 Q30 76 50 84 Z" fill="{CREAM}"/>
<path d="M50 32 Q70 22 88 26 L88 80 Q70 76 50 84 Z" fill="{CREAM}"/>
<circle cx="26" cy="44" r="6" fill="{GOLD}"/>
<path d="M16 66 Q24 54 32 62 Q38 52 46 64 L46 72 Q30 68 16 72 Z" fill="{SAGE}"/>
<path d="M58 40 Q70 36 82 38 M58 50 Q70 46 82 48 M58 60 Q70 56 82 58 M58 70 Q66 67 74 68" fill="none" stroke="{LSLATE}" stroke-width="2.2"/>
<path d="M62 30 L62 12 L70 12 L70 30 L66 26 Z" fill="{ROSE}"/>
'''

I["Lullaby"] = f'''
<path d="M30 10 a18 18 0 1 0 22 26 a14 14 0 1 1 -22 -26 Z" fill="{GOLD}"/>
<path d="M60 18 l2 4 4.5 .6 -3.3 3 .9 4.5 -4.1 -2.2 -4.1 2.2 .9 -4.5 -3.3 -3 4.5 -.6 Z" fill="{LGOLD}" stroke-width="1.3"/>
{thick("M50 74 L50 44 L84 36 L84 66", SLATE, 3.5, 7.5, "butt")}
<path d="M50 44 L84 36 L84 46 L50 54 Z" fill="{SLATE}"/>
<ellipse cx="43" cy="76" rx="9" ry="7" transform="rotate(-20 43 76)" fill="{SLATE}"/>
<ellipse cx="77" cy="68" rx="9" ry="7" transform="rotate(-20 77 68)" fill="{SLATE}"/>
{thick("M24 92 L24 66 Q32 70 34 78", ROSE, 3.5, 7.5)}
<ellipse cx="17" cy="93" rx="8" ry="6" transform="rotate(-20 17 93)" fill="{ROSE}"/>
'''

_fingers = "".join(
    f'<ellipse cx="{x}" cy="{y}" rx="5.2" ry="9" transform="rotate({a} {x} {y})" fill="{ROSE}"/>'
    for x, y, a in ((36, 36, -18), (46, 30, -6), (57, 30, 6), (67, 36, 18), (29, 58, -55)))
I["Handprint"] = f'''
<rect x="8" y="8" width="84" height="84" rx="4" fill="{LWOOD}"/>
<rect x="15" y="15" width="70" height="70" fill="{CREAM}"/>
{_fingers}
<ellipse cx="52" cy="58" rx="17" ry="16" fill="{ROSE}"/>
{heart(76, 76, 0.42, GOLD, 1.1)}
<path d="M20 78 L40 78" fill="none" stroke="{LSLATE}" stroke-width="2"/>
'''

_ticks = "".join(
    f'<path d="M{50 + 25 * math.sin(math.radians(a)):.1f} {58 - 25 * math.cos(math.radians(a)):.1f} '
    f'L{50 + 29 * math.sin(math.radians(a)):.1f} {58 - 29 * math.cos(math.radians(a)):.1f}" fill="none" stroke-width="2"/>'
    for a in range(0, 360, 30))
I["Pocket Watch"] = f'''
{thick("M50 20 Q78 6 90 30 Q96 46 86 56", GOLD, 2.5, 5.5)}
<rect x="44" y="12" width="12" height="9" rx="3" fill="{GOLD}"/>
<circle cx="50" cy="58" r="38" fill="{GOLD}"/>
<circle cx="50" cy="58" r="31" fill="{CREAM}"/>
{_ticks}
<path d="M50 58 L50 38 M50 58 L64 66" fill="none" stroke-width="3"/>
<circle cx="50" cy="58" r="3.5" fill="{GOLD}"/>
{hilite("M22 44 Q26 34 34 30", 2.5)}
'''

# ---------------------------------------------------------------- caring for baby
_slats = "".join(f'<rect x="{x}" y="34" width="5" height="44" fill="{W}"/>' for x in range(22, 80, 9))
I["Crib"] = f'''
<rect x="10" y="16" width="9" height="80" rx="3" fill="{LWOOD}"/>
<rect x="81" y="16" width="9" height="80" rx="3" fill="{LWOOD}"/>
<rect x="19" y="34" width="62" height="42" fill="{PALE}" stroke="none"/>
<circle cx="38" cy="56" r="9" fill="{SKIN2}"/>
<path d="M29 54 Q31 45 38 46 Q45 45 47 54 Q40 50 29 54 Z" fill="{INK}"/>
{shut_eye(35, 57, 1.8)}{shut_eye(41, 57, 1.8)}
<path d="M30 62 Q50 56 78 60 L78 76 L26 76 Z" fill="{SAGE}"/>
<path d="M30 62 Q50 56 78 60" fill="none" stroke="{LSAGE}" stroke-width="2"/>
<rect x="24" y="34" width="4" height="42" fill="{W}"/><rect x="72" y="34" width="4" height="42" fill="{W}"/>
<rect x="15" y="26" width="70" height="9" rx="3" fill="{LWOOD}"/>
<rect x="15" y="74" width="70" height="9" rx="3" fill="{LWOOD}"/>
{heart(64, 48, 0.5, BLUSH, 1.2)}
<path d="M64 8 L70 8 L64 14 L70 14 M74 4 L78 4 L74 9 L78 9" fill="none" stroke="{SLATE}" stroke-width="1.8"/>
'''

I["Bottle"] = f'''
<path d="M42 22 Q42 8 50 8 Q58 8 58 22 Z" fill="{LGOLD}"/>
<rect x="34" y="20" width="32" height="12" rx="3" fill="{SAGE}"/>
<path d="M36 32 L64 32 L66 88 Q66 94 60 94 L40 94 Q34 94 34 88 Z" fill="{PALE}"/>
<path d="M35 58 L65 58 L66 88 Q66 94 60 94 L40 94 Q34 94 34 88 Z" fill="{W}"/>
<path d="M58 42 L64 42 M60 52 L64 52 M58 62 L64 62 M60 72 L64 72 M58 82 L64 82" fill="none" stroke="{SLATE}" stroke-width="1.8"/>
{heart(46, 74, 0.5, BLUSH, 1.2)}
{hilite("M40 38 L40 52", 2.6)}
'''

I["Stroller"] = f'''
{thick("M78 50 L88 24 L96 24", DARK, 3.5, 7.5)}
<path d="M16 50 L82 50 Q82 76 58 78 L40 78 Q16 76 16 50 Z" fill="{SAGE}"/>
<path d="M16 50 Q16 18 50 16 L50 50 Z" fill="{DSAGE}"/>
<path d="M24 34 Q34 28 42 30 M20 44 Q32 36 46 38" fill="none" stroke="{LSAGE}" stroke-width="2"/>
<path d="M34 78 L30 86 M66 78 L70 86" fill="none" stroke-width="3"/>
<circle cx="30" cy="88" r="8" fill="{DARK}"/><circle cx="30" cy="88" r="3" fill="{GRAY}"/>
<circle cx="70" cy="88" r="8" fill="{DARK}"/><circle cx="70" cy="88" r="3" fill="{GRAY}"/>
{heart(66, 63, 0.55, CREAM, 1.3)}
'''

I["Bath Tub"] = f'''
<circle cx="30" cy="30" r="9" fill="{PALE}"/><circle cx="46" cy="22" r="7" fill="{PALE}"/><circle cx="62" cy="30" r="10" fill="{PALE}"/>
<circle cx="76" cy="22" r="6" fill="{PALE}"/><circle cx="20" cy="16" r="5" fill="{PALE}"/>
{hilite("M26 26 Q28 24 30 24", 2)}{hilite("M58 26 Q60 24 62 24", 2)}
<path d="M10 46 L90 46 Q90 82 66 84 L34 84 Q10 82 10 46 Z" fill="{W}"/>
<path d="M14 54 Q50 60 86 54" fill="none" stroke="{LSLATE}" stroke-width="2.4"/>
<rect x="6" y="40" width="88" height="9" rx="4" fill="{LSLATE}"/>
<path d="M24 84 L18 96 L28 96 L32 84 Z M76 84 L82 96 L72 96 L68 84 Z" fill="{GOLD}"/>
{heart(50, 70, 0.6, BLUSH, 1.3)}
'''

I["Onesie"] = f'''
<path d="M32 12 Q50 24 68 12 L90 26 L80 42 L70 36 L70 70 Q70 82 62 84 L58 94 L42 94 L38 84 Q30 82 30 70 L30 36 L20 42 L10 26 Z" fill="{LGOLD}"/>
<path d="M32 12 Q50 24 68 12" fill="none" stroke="{SAGE}" stroke-width="4"/>
<path d="M10 26 L20 42 M90 26 L80 42" fill="none" stroke="{SAGE}" stroke-width="4"/>
<path d="M42 94 L58 94" fill="none" stroke="{SAGE}" stroke-width="4"/>
{heart(50, 50, 0.85, ROSE, 1.5)}
<circle cx="44" cy="88" r="1.8" fill="{W}"/><circle cx="50" cy="88" r="1.8" fill="{W}"/><circle cx="56" cy="88" r="1.8" fill="{W}"/>
'''

I["Car Seat"] = f'''
{thick("M20 52 Q50 8 82 52", GRAY, 5, 9.5)}
<path d="M10 48 Q8 88 50 88 Q88 88 90 60 L64 60 Q48 60 40 48 Z" fill="{SLATE}"/>
<path d="M18 52 Q18 80 50 80 Q76 80 80 66 L60 66 Q46 66 38 54 Z" fill="{LSLATE}"/>
<circle cx="32" cy="58" r="9" fill="{SKIN}"/>
<path d="M24 56 Q26 47 34 49 Q31 53 24 56 Z" fill="{WOOD}"/>
{shut_eye(30, 59, 1.8)}{shut_eye(36, 59, 1.8)}
<path d="M42 66 Q56 70 76 68 L74 76 Q56 78 42 72 Z" fill="{LGOLD}"/>
<path d="M10 48 Q8 22 34 18 L38 30 Q20 32 20 48 Z" fill="{SAGE}"/>
<path d="M12 90 Q50 100 88 90" fill="none" stroke="{DARK}" stroke-width="5"/>
'''

I["Baby Carrier"] = f'''
{person(50, 6, 1.45, SLATE, SKIN2, INK)}
<path d="M22 98 Q22 58 50 54 Q78 58 78 98 Z" fill="{SLATE}"/>
<path d="M26 98 L36 56 L44 56 L34 98 Z M74 98 L64 56 L56 56 L66 98 Z" fill="{DSAGE}"/>
<path d="M32 64 Q50 58 68 64 Q70 88 50 94 Q30 88 32 64 Z" fill="{SAGE}"/>
<circle cx="50" cy="60" r="10" fill="{SKIN}"/>
<path d="M40 58 Q42 48 50 49 Q58 48 60 58 Q52 54 40 58 Z" fill="{WOOD}"/>
{shut_eye(46, 61, 2)}{shut_eye(54, 61, 2)}
<path d="M32 70 Q50 76 68 70" fill="none" stroke="{LSAGE}" stroke-width="2.5"/>
'''

I["Mobile"] = f'''
<path d="M50 4 L50 18 M22 30 L22 52 M50 26 L50 62 M78 30 L78 48" fill="none" stroke-width="1.6"/>
{thick("M50 6 m-4 0 a4 4 0 1 0 8 0", DARK, 2, 5)}
{thick("M16 30 Q50 14 84 30", LWOOD, 4, 8)}
<path d="M22 52 l3.5 7 7.5 1 -5.5 5.2 1.4 7.5 -6.9 -3.6 -6.9 3.6 1.4 -7.5 -5.5 -5.2 7.5 -1 Z" fill="{GOLD}"/>
<path d="M44 64 a12 12 0 1 0 14 16 a9 9 0 1 1 -14 -16 Z" fill="{LGOLD}"/>
<path d="M66 58 Q66 48 74 48 Q78 42 84 46 Q92 46 92 54 Q94 60 88 62 L70 62 Q66 62 66 58 Z" fill="{PALE}"/>
{heart(78, 74, 0.55, BLUSH, 1.3)}
<path d="M78 62 L78 68" fill="none" stroke-width="1.4"/>
'''

# ---------------------------------------------------------------- growing & hope
I["Bird Nest"] = f'''
{leaf(80, 60, 22, 60, SAGE, 8)}
<ellipse cx="38" cy="46" rx="10" ry="13" fill="{LSLATE}"/>
<ellipse cx="62" cy="46" rx="10" ry="13" fill="{PALE}"/>
<ellipse cx="50" cy="50" rx="10" ry="13" fill="{W}"/>
<circle cx="47" cy="45" r="1.4" fill="{SLATE}" stroke="none"/><circle cx="53" cy="52" r="1.2" fill="{SLATE}" stroke="none"/>
<path d="M10 52 Q12 84 50 86 Q88 84 90 52 Q70 62 50 60 Q30 62 10 52 Z" fill="{WOOD}"/>
<path d="M14 60 Q40 72 70 64 M18 70 Q44 80 82 66 M30 80 Q50 82 74 76 M8 54 L20 50 M80 50 L94 50" fill="none" stroke="{DWOOD}" stroke-width="2.2"/>
'''

_marks = "".join(f'<path d="M36 {y} L{44 if i % 2 else 48} {y}" fill="none" stroke="{SLATE}" stroke-width="2"/>' for i, y in enumerate(range(22, 90, 8)))
I["Growth Chart"] = f'''
{thick("M42 4 L50 0 L58 4", DARK, 2, 5)}
<rect x="30" y="8" width="40" height="88" rx="2" fill="{CREAM}"/>
<rect x="26" y="5" width="48" height="6" rx="3" fill="{LWOOD}"/>
{_marks}
<path d="M56 30 L66 30 M56 52 L66 52 M56 72 L66 72" fill="none" stroke="{ROSE}" stroke-width="2.2"/>
{heart(61, 26, 0.32, ROSE, 1)}<path d="M61 44 l2 4 4 .5 -3 2.8 .8 4 -3.8 -2 -3.8 2 .8 -4 -3 -2.8 4 -.5 Z" fill="{GOLD}" stroke-width="1"/>
{heart(61, 67, 0.32, SAGE, 1)}
<path d="M70 96 L70 58" fill="none"/>
<circle cx="84" cy="48" r="8" fill="{SKIN2}"/>
<path d="M76 46 Q78 38 84 39 Q90 38 92 46 Q86 42 76 46 Z" fill="{INK}"/>
<path d="M74 96 L74 66 Q74 58 84 58 Q94 58 94 66 L94 96 Z" fill="{LGOLD}"/>
<path d="M84 76 L84 96" fill="none" stroke-width="1.4"/>
<path d="M66 40 L76 40" fill="none" stroke="{ROSE}" stroke-width="2.5"/>
'''

def _shoe(col):
    return (f'<path d="M8 66 Q8 44 24 42 L36 42 Q40 56 56 58 Q72 60 74 70 Q74 78 64 78 L14 78 Q8 78 8 70 Z" fill="{col}"/>'
            f'<path d="M8 72 L74 72 Q74 80 64 80 L14 80 Q8 80 8 74 Z" fill="{W}"/>'
            f'<path d="M38 50 L44 46 M42 54 L48 50 M48 56 L52 52" fill="none" stroke-width="2"/>'
            f'<path d="M22 42 Q24 36 30 36 L36 36 L36 42" fill="{col}"/>')
I["Baby Shoes"] = f'''
<g transform="translate(22,-12)">{_shoe(LSLATE)}</g>
<g transform="translate(4,14)">{_shoe(LGOLD)}</g>
{heart(18, 20, 0.5, ROSE, 1.3)}
'''

def _block(x, y, s, face, top, side, mark):
    return (f'<path d="M{x} {y} L{x + s} {y} L{x + s} {y + s} L{x} {y + s} Z" fill="{face}"/>'
            f'<path d="M{x} {y} L{x + s * 0.3} {y - s * 0.25} L{x + s * 1.3} {y - s * 0.25} L{x + s} {y} Z" fill="{top}"/>'
            f'<path d="M{x + s} {y} L{x + s * 1.3} {y - s * 0.25} L{x + s * 1.3} {y + s * 0.75} L{x + s} {y + s} Z" fill="{side}"/>'
            f'<rect x="{x + s * 0.14}" y="{y + s * 0.14}" width="{s * 0.72}" height="{s * 0.72}" rx="2" fill="none" stroke="{W}" stroke-width="1.6"/>'
            + mark(x + s / 2, y + s / 2))
_star = lambda x, y: f'<path transform="translate({x},{y}) scale(0.9)" d="M0 -10 l3 6.5 7 .8 -5.2 4.8 1.4 7 -6.2 -3.5 -6.2 3.5 1.4 -7 -5.2 -4.8 7 -.8 Z" fill="{W}" stroke-width="1.4"/>'
_dot = lambda x, y: f'<circle cx="{x}" cy="{y}" r="7" fill="{W}" stroke-width="1.4"/>'
I["Building Blocks"] = f'''
{_block(6, 58, 34, SAGE, LSAGE, DSAGE, _dot)}
{_block(46, 58, 34, LSLATE, PALE, SLATE, _star)}
{_block(26, 18, 34, BLUSH, CREAM, ROSE, lambda x, y: heart(x, y + 1, 0.7, W, 1.5))}
'''

I["Moon & Stars"] = f'''
<path d="M50 10 a40 40 0 1 0 40 52 a32 32 0 1 1 -40 -52 Z" fill="{GOLD}"/>
{shut_eye(38, 52, 3)}
<path d="M34 64 Q40 68 46 64" fill="none" stroke-width="1.6"/>
<circle cx="30" cy="60" r="3" fill="{BLUSH}" stroke="none"/>
<path d="M76 14 l3 6.5 7 .8 -5.2 4.8 1.4 7 -6.2 -3.5 -6.2 3.5 1.4 -7 -5.2 -4.8 7 -.8 Z" fill="{LGOLD}"/>
<path d="M84 46 l2 4 4.5 .6 -3.3 3 .9 4.5 -4.1 -2.2 -4.1 2.2 .9 -4.5 -3.3 -3 4.5 -.6 Z" fill="{LGOLD}" stroke-width="1.4"/>
<circle cx="62" cy="30" r="2.4" fill="{LGOLD}" stroke-width="1.2"/>
'''

_rays = "".join(
    f'<path d="M{50 + 30 * math.cos(math.radians(a)):.1f} {62 - 30 * math.sin(math.radians(a)):.1f} '
    f'L{50 + 42 * math.cos(math.radians(a)):.1f} {62 - 42 * math.sin(math.radians(a)):.1f}" fill="none" stroke="{GOLD}" stroke-width="4.5"/>'
    for a in range(15, 180, 30))
I["Sunrise"] = f'''
{_rays}
<path d="M24 64 A26 26 0 0 1 76 64 Z" fill="{GOLD}"/>
{hilite("M34 52 Q38 46 44 44", 2.6)}
<path d="M4 70 Q30 56 56 68 Q76 58 96 66 L96 96 L4 96 Z" fill="{SAGE}"/>
<path d="M4 82 Q36 70 66 82 Q82 76 96 80 L96 96 L4 96 Z" fill="{DSAGE}"/>
'''

# ---------------------------------------------------------------- boy
I["Sailboat"] = f'''
<path d="M50 10 L50 66" fill="none" stroke-width="3"/>
<path d="M53 14 L84 60 L53 60 Z" fill="{W}"/>
<path d="M47 22 L22 60 L47 60 Z" fill="{LSLATE}"/>
<path d="M50 10 L64 14 L50 18 Z" fill="{GOLD}"/>
<path d="M12 66 L88 66 L78 82 L22 82 Z" fill="{NAVY}"/>
<path d="M20 70 L80 70" fill="none" stroke="{W}" stroke-width="2"/>
<path d="M4 90 Q14 84 24 90 Q34 96 44 90 Q54 84 64 90 Q74 96 84 90 Q90 86 96 90" fill="none" stroke="{SLATE}" stroke-width="3"/>
'''

I["Toy Train"] = f'''
<path d="M20 22 Q16 12 24 10 Q26 4 34 8 Q42 6 40 14 Q44 20 36 22 Z" fill="{PALE}"/>
<rect x="22" y="26" width="12" height="18" fill="{DARK}"/>
<rect x="12" y="44" width="50" height="28" rx="3" fill="{SLATE}"/>
<rect x="40" y="26" width="24" height="46" rx="3" fill="{NAVY}"/>
<rect x="46" y="32" width="12" height="12" rx="2" fill="{LGOLD}"/>
<path d="M36 22 L68 22 L68 28 L36 28 Z" fill="{GOLD}"/>
<path d="M4 72 L12 60 L12 72 Z" fill="{GOLD}"/>
<rect x="70" y="48" width="26" height="24" rx="3" fill="{SAGE}"/>
<path d="M62 64 L70 64" fill="none" stroke-width="3"/>
<circle cx="24" cy="78" r="8" fill="{DARK}"/><circle cx="50" cy="78" r="8" fill="{DARK}"/><circle cx="83" cy="78" r="7" fill="{DARK}"/>
<circle cx="24" cy="78" r="3" fill="{GOLD}"/><circle cx="50" cy="78" r="3" fill="{GOLD}"/><circle cx="83" cy="78" r="2.6" fill="{GOLD}"/>
<path d="M4 92 L96 92" fill="none" stroke="{WOOD}" stroke-width="3"/>
'''

I["Red Wagon"] = f'''
{thick("M78 56 L94 22", DARK, 3.5, 7.5)}
{thick("M88 22 L100 22", DARK, 3.5, 7.5)}
<path d="M8 40 L80 40 L76 66 L12 66 Z" fill="{RED}"/>
<path d="M12 48 L76 48" fill="none" stroke="{W}" stroke-width="2.5"/>
<path d="M30 40 Q30 28 40 30 Q44 22 52 28 Q60 26 58 40 Z" fill="{LSLATE}"/>
<circle cx="26" cy="76" r="11" fill="{DARK}"/><circle cx="26" cy="76" r="4" fill="{GRAY}"/>
<circle cx="64" cy="76" r="11" fill="{DARK}"/><circle cx="64" cy="76" r="4" fill="{GRAY}"/>
'''

I["Fishing Pole"] = f'''
{thick("M12 92 L84 10", WOOD, 3.5, 7)}
<circle cx="30" cy="72" r="7" fill="{GRAY}"/><circle cx="30" cy="72" r="2.5" fill="{DARK}"/>
<path d="M84 10 Q92 30 88 56" fill="none" stroke-width="1.3"/>
<circle cx="88" cy="56" r="6" fill="{RED}"/>
<path d="M82 56 A6 6 0 0 0 94 56 Z" fill="{W}"/>
<path d="M88 62 L88 70" fill="none" stroke-width="1.3"/>
<path d="M56 84 Q70 70 84 80 L92 72 L92 92 L84 86 Q70 96 56 84 Z" fill="{LSLATE}"/>
{eye(64, 82, 1.8)}
<path d="M48 94 Q58 88 68 94 Q78 100 90 94" fill="none" stroke="{SLATE}" stroke-width="2.6"/>
'''

I["Ball Glove"] = f'''
<path d="M30 92 Q14 86 12 66 L10 34 Q10 26 17 26 Q23 26 24 34 L25 22 Q25 14 32 14 Q39 14 39 22 L40 16 Q40 8 47 8 Q54 8 54 16 L55 20 Q56 12 63 13 Q70 14 69 22 L68 52 L78 42 Q86 36 90 44 Q92 50 86 56 L74 76 Q68 90 52 94 Z" fill="{WOOD}"/>
<path d="M24 34 L26 60 M39 22 L40 58 M54 16 L54 56" fill="none" stroke="{DWOOD}" stroke-width="2.2"/>
<path d="M30 92 Q46 98 58 92 L56 86 Q44 90 32 86 Z" fill="{DWOOD}"/>
<circle cx="64" cy="62" r="14" fill="{W}"/>
<path d="M54 52 Q60 62 54 72 M74 52 Q68 62 74 72" fill="none" stroke="{RED}" stroke-width="1.8"/>
'''

I["Kite"] = f'''
<path d="M50 6 L80 40 L50 72 L20 40 Z" fill="{LSLATE}"/>
<path d="M50 6 L80 40 L50 40 Z M50 40 L50 72 L20 40 Z" fill="{SLATE}"/>
<path d="M50 6 L50 72 M20 40 L80 40" fill="none" stroke-width="1.6"/>
<path d="M50 72 Q40 80 46 88 Q52 96 40 99" fill="none" stroke-width="1.4"/>
{bow(44, 82, 0.4, GOLD)}{bow(46, 94, 0.4, SAGE)}
<path d="M80 40 Q88 60 96 92" fill="none" stroke-width="1.2"/>
'''

I["Puppy"] = f'''
<path d="M26 96 Q24 66 50 64 Q76 66 74 96 Z" fill="{LWOOD}"/>
<path d="M40 76 Q50 84 60 76 L58 96 L42 96 Z" fill="{CREAM}"/>
<ellipse cx="50" cy="44" rx="26" ry="24" fill="{LWOOD}"/>
<path d="M26 30 Q12 32 12 54 Q14 66 24 62 Q28 46 30 36 Z" fill="{WOOD}"/>
<path d="M74 30 Q88 32 88 54 Q86 66 76 62 Q72 46 70 36 Z" fill="{WOOD}"/>
<ellipse cx="50" cy="56" rx="13" ry="10" fill="{CREAM}"/>
<ellipse cx="50" cy="50" rx="5" ry="3.6" fill="{INK}"/>
{eye(40, 40, 2.8)}{eye(60, 40, 2.8)}
<path d="M44 58 Q47 62 50 58 Q53 62 56 58" fill="none" stroke-width="1.5"/>
<path d="M30 70 Q50 78 70 70 L70 76 Q50 84 30 76 Z" fill="{SLATE}"/>
<circle cx="50" cy="80" r="3.5" fill="{GOLD}"/>
'''

I["Teddy Bear"] = f'''
<circle cx="26" cy="18" r="10" fill="{WOOD}"/><circle cx="74" cy="18" r="10" fill="{WOOD}"/>
<circle cx="26" cy="18" r="5" fill="{LWOOD}"/><circle cx="74" cy="18" r="5" fill="{LWOOD}"/>
<ellipse cx="22" cy="68" rx="9" ry="13" transform="rotate(30 22 68)" fill="{WOOD}"/>
<ellipse cx="78" cy="68" rx="9" ry="13" transform="rotate(-30 78 68)" fill="{WOOD}"/>
<ellipse cx="34" cy="88" rx="11" ry="9" fill="{WOOD}"/><ellipse cx="66" cy="88" rx="11" ry="9" fill="{WOOD}"/>
<ellipse cx="50" cy="72" rx="22" ry="22" fill="{WOOD}"/>
<ellipse cx="50" cy="74" rx="13" ry="14" fill="{LWOOD}"/>
<circle cx="50" cy="34" r="22" fill="{WOOD}"/>
<ellipse cx="50" cy="42" rx="10" ry="8" fill="{LWOOD}"/>
<ellipse cx="50" cy="38" rx="4" ry="3" fill="{INK}"/>
{eye(41, 30, 2.6)}{eye(59, 30, 2.6)}
<path d="M46 45 Q50 48 54 45" fill="none" stroke-width="1.4"/>
<ellipse cx="34" cy="88" rx="5" ry="4" fill="{LWOOD}"/><ellipse cx="66" cy="88" rx="5" ry="4" fill="{LWOOD}"/>
{heart(50, 72, 0.5, LSLATE, 1.2)}
'''

# ---------------------------------------------------------------- girl
I["Tea Set"] = f'''
<g transform="translate(-2,-6) scale(0.7)">
<path d="M72 60 Q86 54 90 36 L85 34 Q82 46 72 50 Z" fill="{BLUSH}"/>
{thick("M26 48 Q8 50 12 66 Q15 76 26 74", BLUSH, 5, 10)}
<ellipse cx="50" cy="62" rx="27" ry="25" fill="{BLUSH}"/>
<path d="M24 62 Q50 70 76 62" fill="none" stroke="{ROSE}" stroke-width="4"/>
<ellipse cx="50" cy="38" rx="18" ry="5" fill="{ROSE}"/>
<path d="M38 37 Q40 26 50 26 Q60 26 62 37 Z" fill="{BLUSH}"/>
<circle cx="50" cy="23" r="4" fill="{ROSE}"/>
</g>
<ellipse cx="68" cy="88" rx="26" ry="6" fill="{CREAM}"/>
<path d="M50 64 L86 64 Q84 86 68 86 Q52 86 50 64 Z" fill="{W}"/>
{thick("M85 68 Q96 68 94 76 Q92 82 82 80", W, 3.5, 7.5)}
<path d="M52 70 Q68 76 84 70" fill="none" stroke="{ROSE}" stroke-width="2.6"/>
{heart(68, 79, 0.35, PINK, 1)}
<path d="M62 58 Q60 52 64 46 M72 58 Q70 52 74 46" fill="none" stroke="{GRAY}" stroke-width="1.8"/>
'''

def _slipper(x, y, ang):
    return (f'<g transform="translate({x},{y}) rotate({ang})">'
            f'<ellipse cx="0" cy="0" rx="14" ry="32" fill="{PINK}"/>'
            f'<ellipse cx="0" cy="8" rx="9" ry="20" fill="{BLUSH}"/>'
            f'<path d="M-7 -10 Q0 -14 7 -10" fill="none" stroke="{ROSE}" stroke-width="2"/>'
            + bow(0, -12, 0.3, ROSE) + '</g>')


I["Ballet Slippers"] = f'''
<path d="M30 70 Q14 82 10 96 M40 72 Q50 86 46 98 M66 70 Q60 86 66 98 M74 70 Q88 80 92 96" fill="none" stroke="{ROSE}" stroke-width="2.6"/>
{_slipper(34, 46, -12)}{_slipper(68, 46, 12)}
'''


I["Butterfly"] = f'''
<path d="M48 46 Q30 4 10 16 Q2 34 22 46 Q4 56 14 76 Q30 88 48 56 Z" fill="{PINK}"/>
<path d="M52 46 Q70 4 90 16 Q98 34 78 46 Q96 56 86 76 Q70 88 52 56 Z" fill="{PINK}"/>
<path d="M44 44 Q30 18 18 24 Q14 36 30 44 Z M56 44 Q70 18 82 24 Q86 36 70 44 Z" fill="{BLUSH}"/>
<circle cx="24" cy="64" r="5" fill="{GOLD}"/><circle cx="76" cy="64" r="5" fill="{GOLD}"/>
<circle cx="26" cy="30" r="3" fill="{W}"/><circle cx="74" cy="30" r="3" fill="{W}"/>
<ellipse cx="50" cy="52" rx="5" ry="22" fill="{DARK}"/>
<path d="M48 32 Q42 18 36 14 M52 32 Q58 18 64 14" fill="none" stroke-width="1.8"/>
<circle cx="36" cy="14" r="2.4" fill="{DARK}"/><circle cx="64" cy="14" r="2.4" fill="{DARK}"/>
'''

I["Ladybug"] = f'''
<path d="M20 20 Q30 26 34 34 M80 20 Q70 26 66 34" fill="none" stroke-width="2"/>
<circle cx="20" cy="20" r="3" fill="{DARK}"/><circle cx="80" cy="20" r="3" fill="{DARK}"/>
<path d="M14 58 L6 56 M14 70 L6 74 M86 58 L94 56 M86 70 L94 74 M22 82 L16 90 M78 82 L84 90" fill="none" stroke-width="2.6"/>
<circle cx="50" cy="36" r="16" fill="{DARK}"/>
{eye(43, 34, 2.6).replace(INK, W)}{eye(57, 34, 2.6).replace(INK, W)}
<ellipse cx="50" cy="64" rx="36" ry="30" fill="{RED}"/>
<path d="M50 34 L50 94" fill="none" stroke-width="2.4"/>
<circle cx="34" cy="56" r="6" fill="{DARK}"/><circle cx="66" cy="56" r="6" fill="{DARK}"/>
<circle cx="30" cy="76" r="5" fill="{DARK}"/><circle cx="70" cy="76" r="5" fill="{DARK}"/>
<circle cx="50" cy="44" r="0" fill="none"/>
{hilite("M24 50 Q28 42 36 40", 2.6)}
'''

I["Tree Swing"] = f'''
<path d="M2 14 Q40 6 98 16 L98 26 Q50 16 2 24 Z" fill="{WOOD}"/>
{leaf(20, 14, 16, -20, SAGE, 7)}{leaf(76, 16, 18, 15, SAGE, 7)}{leaf(56, 14, 14, -10, DSAGE, 6)}
<path d="M30 22 L28 68 M70 22 L72 68" fill="none" stroke="{INK}" stroke-width="4.5"/>
<path d="M30 22 L28 68 M70 22 L72 68" fill="none" stroke="{LGOLD}" stroke-width="2"/>
<rect x="20" y="66" width="60" height="9" rx="3" fill="{PINK}"/>
{heart(50, 50, 0.6, BLUSH, 1.3)}
<path d="M6 94 Q50 84 94 94" fill="none" stroke="{SAGE}" stroke-width="4"/>
<path d="M14 92 l-2 -6 M22 90 l0 -6 M78 90 l0 -6 M86 92 l2 -6" fill="none" stroke="{DSAGE}" stroke-width="2"/>
'''

_dpet = "".join(f'<ellipse cx="50" cy="20" rx="7.5" ry="15" transform="rotate({a} 50 38)" fill="{W}"/>' for a in range(0, 360, 36))
I["Daisy"] = f'''
{thick("M50 50 Q48 76 50 98", DSAGE, 5, 9)}
{leaf(50, 84, 24, -55, SAGE, 9)}{leaf(50, 76, 22, 55, SAGE, 8)}
{_dpet}
<circle cx="50" cy="38" r="11" fill="{GOLD}"/>
<circle cx="47" cy="35" r="1.6" fill="{AMBER}" stroke="none"/><circle cx="53" cy="40" r="1.6" fill="{AMBER}" stroke="none"/>
'''

_dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{W}" stroke="none"/>' for x, y in ((24, 40), (34, 52), (20, 56), (76, 40), (66, 52), (80, 56), (40, 82), (60, 82)))
I["Hair Bow"] = f'''
{bow(50, 50, 2.3, PINK)}
{_dots}
<rect x="43" y="42" width="14" height="16" rx="4" fill="{ROSE}"/>
'''

I["Rag Doll"] = f'''
<path d="M26 32 Q14 40 16 58 M74 32 Q86 40 84 58" fill="none" stroke="{INK}" stroke-width="9"/>
<path d="M26 32 Q14 40 16 58 M74 32 Q86 40 84 58" fill="none" stroke="{AMBER}" stroke-width="5"/>
{bow(16, 60, 0.35, SAGE)}{bow(84, 60, 0.35, SAGE)}
<rect x="36" y="80" width="10" height="16" rx="3" fill="{W}"/><rect x="54" y="80" width="10" height="16" rx="3" fill="{W}"/>
<path d="M36 92 L46 92 L46 96 L36 96 Z M54 92 L64 92 L64 96 L54 96 Z" fill="{DARK}"/>
{thick("M36 56 L22 72", SKIN, 6, 10)}{thick("M64 56 L78 72", SKIN, 6, 10)}
<path d="M40 50 L60 50 L74 84 L26 84 Z" fill="{PINK}"/>
<path d="M30 76 L70 76" fill="none" stroke="{W}" stroke-width="2.4"/>
<rect x="40" y="48" width="20" height="10" fill="{CREAM}"/>
<circle cx="50" cy="32" r="18" fill="{SKIN}"/>
<path d="M32 30 Q32 12 50 12 Q68 12 68 30 Q60 20 50 22 Q40 20 32 30 Z" fill="{AMBER}"/>
<circle cx="43" cy="33" r="2.6" fill="{INK}"/><circle cx="57" cy="33" r="2.6" fill="{INK}"/>
<circle cx="38" cy="39" r="3" fill="{PINK}" stroke="none"/><circle cx="62" cy="39" r="3" fill="{PINK}" stroke="none"/>
<path d="M46 41 Q50 44 54 41" fill="none" stroke="{ROSE}" stroke-width="1.6"/>
'''

# ---------------------------------------------------------------- mystery
I["Wrapped Gift"] = f'''
<rect x="16" y="44" width="68" height="48" rx="3" fill="{GOLD}"/>
<rect x="12" y="34" width="76" height="14" rx="3" fill="{LGOLD}"/>
<rect x="44" y="34" width="12" height="58" fill="{SAGE}"/>
<path d="M50 34 C36 14 18 22 28 32 C34 38 44 36 50 34 Z M50 34 C64 14 82 22 72 32 C66 38 56 36 50 34 Z" fill="{SAGE}"/>
<circle cx="50" cy="34" r="5" fill="{DSAGE}"/>
<circle cx="28" cy="64" r="2.6" fill="{W}" stroke="none"/><circle cx="72" cy="78" r="2.6" fill="{W}" stroke="none"/>
<circle cx="30" cy="82" r="2.6" fill="{W}" stroke="none"/><circle cx="70" cy="60" r="2.6" fill="{W}" stroke="none"/>
'''

I["Sealed Envelope"] = f'''
<rect x="8" y="24" width="84" height="56" rx="4" fill="{CREAM}"/>
<path d="M8 80 L40 54 M92 80 L60 54" fill="none" stroke-width="1.6"/>
<path d="M10 26 L50 58 L90 26 Z" fill="{LGOLD}"/>
<path d="M50 44 q8 -2 13 4 q6 7 1 14 q-5 7 -14 6 q-9 1 -14 -6 q-5 -7 1 -14 q5 -6 13 -4 Z" fill="{SAGE}"/>
<path d="M50 49 l3 6 6.5 .8 -4.8 4.5 1.3 6.4 -6 -3.3 -6 3.3 1.3 -6.4 -4.8 -4.5 6.5 -.8 Z" fill="{LSAGE}" stroke-width="1.4"/>
<path d="M76 10 l0 8 M72 14 l8 0 M20 8 l0 6 M17 11 l6 0" fill="none" stroke="{GOLD}" stroke-width="2.6"/>
'''

_cal = "".join(f'<rect x="{18 + c * 13}" y="{42 + r * 12}" width="9" height="8" rx="1.5" fill="{PALE}" stroke-width="1"/>'
               for r in range(4) for c in range(5) if (r, c) != (2, 3))
I["Due Date Calendar"] = f'''
<rect x="10" y="18" width="80" height="76" rx="5" fill="{W}"/>
<path d="M10 23 Q10 18 15 18 L85 18 Q90 18 90 23 L90 36 L10 36 Z" fill="{SAGE}"/>
<rect x="26" y="8" width="7" height="16" rx="3" fill="{GRAY}"/><rect x="67" y="8" width="7" height="16" rx="3" fill="{GRAY}"/>
{_cal}
<circle cx="61.5" cy="70" r="10" fill="{LGOLD}"/>
{heart(61.5, 70, 0.55, ROSE, 1.2)}
'''

I["Hourglass"] = f'''
<rect x="16" y="6" width="68" height="10" rx="3" fill="{WOOD}"/>
<rect x="16" y="84" width="68" height="10" rx="3" fill="{WOOD}"/>
<path d="M22 16 L22 84 M78 16 L78 84" fill="none" stroke="{INK}" stroke-width="7"/>
<path d="M22 16 L22 84 M78 16 L78 84" fill="none" stroke="{LWOOD}" stroke-width="3.5"/>
<path d="M30 16 L70 16 Q70 38 54 50 Q70 62 70 84 L30 84 Q30 62 46 50 Q30 38 30 16 Z" fill="{PALE}"/>
<path d="M38 34 L62 34 Q58 42 50 46 Q42 42 38 34 Z" fill="{GOLD}"/>
<path d="M50 50 L50 72" fill="none" stroke="{GOLD}" stroke-width="2"/>
<path d="M34 84 Q36 70 50 68 Q64 70 66 84 Z" fill="{GOLD}"/>
{hilite("M36 22 Q38 30 42 34", 2.2)}
'''

I["Duckling"] = f'''
<path d="M18 62 Q10 50 18 46 Q26 56 30 56 Z" fill="{LGOLD}"/>
<path d="M18 60 Q18 86 52 86 Q80 86 80 64 Q80 52 70 50 L40 52 Q20 52 18 60 Z" fill="{LGOLD}"/>
<circle cx="64" cy="36" r="18" fill="{LGOLD}"/>
<path d="M58 18 Q60 10 66 14 Q64 18 62 20 Z" fill="{LGOLD}"/>
<path d="M80 38 Q94 38 94 44 Q92 48 80 46 Z" fill="{AMBER}"/>
{eye(70, 32, 2.6)}
<circle cx="64" cy="42" r="3" fill="{BLUSH}" stroke="none"/>
<path d="M30 64 Q40 76 56 66" fill="none" stroke-width="1.6"/>
<path d="M36 86 L32 94 L42 94 Z M56 86 L52 94 L62 94 Z" fill="{AMBER}"/>
'''

_fluff = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{W}"/>' for x, y, r in
                 ((24, 54, 12), (36, 44, 12), (52, 42, 12), (66, 48, 12), (72, 62, 12), (60, 72, 12), (42, 74, 12), (26, 68, 12)))
I["Lamb"] = f'''<g transform="translate(-5,2)">
<rect x="28" y="72" width="7" height="20" rx="3" fill="{DARK}"/><rect x="56" y="72" width="7" height="20" rx="3" fill="{DARK}"/>
{_fluff}
<ellipse cx="48" cy="58" rx="26" ry="18" fill="{W}" stroke="none"/>
<ellipse cx="62" cy="36" rx="9" ry="4.5" transform="rotate(-25 62 36)" fill="{BLUSH}"/>
<ellipse cx="92" cy="36" rx="9" ry="4.5" transform="rotate(25 92 36)" fill="{BLUSH}"/>
<ellipse cx="77" cy="42" rx="13" ry="15" fill="{CREAM}"/>
<circle cx="70" cy="28" r="6" fill="{W}"/><circle cx="78" cy="25" r="6.5" fill="{W}"/><circle cx="85" cy="29" r="6" fill="{W}"/>
{shut_eye(72, 42, 2.4)}{shut_eye(82, 42, 2.4)}
<path d="M74 50 Q77 53 80 50" fill="none" stroke-width="1.4"/>
<circle cx="68" cy="48" r="2.6" fill="{BLUSH}" stroke="none"/><circle cx="86" cy="48" r="2.6" fill="{BLUSH}" stroke="none"/>
</g>
'''

I["Bumblebee"] = f'''
<ellipse cx="38" cy="28" rx="13" ry="19" transform="rotate(-25 38 28)" fill="{PALE}"/>
<ellipse cx="60" cy="26" rx="13" ry="19" transform="rotate(25 60 26)" fill="{PALE}"/>
<path d="M90 62 L98 62 L90 56 Z" fill="{DARK}"/>
<ellipse cx="54" cy="62" rx="36" ry="26" fill="{GOLD}"/>
<path d="M44 37 Q36 62 44 87 L54 88 Q46 62 54 36 Z M66 39 Q58 62 66 86 L74 82 Q68 62 74 42 Z" fill="{DARK}"/>
<circle cx="22" cy="60" r="16" fill="{GOLD}"/>
<path d="M14 46 Q8 34 4 32 M26 45 Q26 32 30 26" fill="none" stroke-width="1.8"/>
<circle cx="4" cy="32" r="2.4" fill="{DARK}"/><circle cx="30" cy="26" r="2.4" fill="{DARK}"/>
{eye(16, 58, 2.4)}{eye(27, 58, 2.4)}
<path d="M17 66 Q21.5 70 26 66" fill="none" stroke-width="1.5"/>
<circle cx="12" cy="64" r="2.6" fill="{BLUSH}" stroke="none"/>
'''

ICONS = I
