"""Christmas theme - icon library.

Drawing style (see theme.json "drawing"): flat cartoon clip-art, bold simple
shapes, one shared dark rounded outline added by engine.svgkit.wrap_icon().
Every icon is inner SVG markup on a 100x100 canvas, drawn back to front, using
only the palette constants below so the whole set matches.

To add an icon: ICONS["Name"] = f'''...shapes...'''  then list "Name" in a
preset in theme.json. Keep it readable at 0.6 inch.
"""
import math
from engine.svgkit import star_pts  # shared helper

R, DR, G, DG, GOLD, W = "#D42A3A", "#9E1B2B", "#2E8B47", "#1D6234", "#F2B632", "#FFFFFF"
SKIN, BR, LBR, DBR, BLUE, LBLUE, INK = "#F6CBA5", "#9A5B2C", "#D19A5E", "#6B3B1A", "#3F7FC1", "#D9ECF8", "#2B2B2B"
GRAY, ORANGE, PINK = "#A9ABB8", "#F28C28", "#F4A3B4"


def holly_leaf(x, y, ang, s=1.0, fill=G):
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
            f'<path d="M0 0 Q5 -8 11 -4 Q15 -12 21 -6 Q27 -12 31 -4 Q37 -8 42 0 Q37 8 31 4 Q27 12 21 6 Q15 12 11 4 Q5 8 0 0 Z" fill="{fill}"/>'
            f'<path d="M3 0 L38 0" fill="none" stroke-width="1.5"/></g>')


def berries(x, y, r=4.5):
    return (f'<circle cx="{x-4}" cy="{y}" r="{r}" fill="{R}"/><circle cx="{x+4}" cy="{y}" r="{r}" fill="{R}"/>'
            f'<circle cx="{x}" cy="{y-6}" r="{r}" fill="{R}"/>')


I = {}  # the library (also exported as ICONS)

I["Santa"] = f'''
<circle cx="50" cy="54" r="20" fill="{SKIN}"/>
<path d="M27 56 Q28 94 50 94 Q72 94 73 56 Q62 68 50 66 Q38 68 27 56 Z" fill="{W}"/>
<ellipse cx="42" cy="64" rx="9" ry="4.5" fill="{W}"/><ellipse cx="58" cy="64" rx="9" ry="4.5" fill="{W}"/>
<circle cx="50" cy="60" r="4" fill="#EE9A8C"/>
<path d="M24 44 Q30 10 62 8 Q78 10 80 22 L76 44 Z" fill="{R}"/>
<rect x="19" y="38" width="62" height="12" rx="6" fill="{W}"/>
<circle cx="81" cy="22" r="7" fill="{W}"/>
<circle cx="43" cy="55" r="2.4" fill="{INK}" stroke="none"/><circle cx="57" cy="55" r="2.4" fill="{INK}" stroke="none"/>
'''

I["Snow Globe"] = f'''
<circle cx="50" cy="46" r="33" fill="{LBLUE}"/>
<path d="M20 60 Q50 52 80 60 Q78 70 70 75 L30 75 Q22 70 20 60 Z" fill="{W}"/>
<path d="M50 24 L62 44 L56 44 L65 58 L35 58 L44 44 L38 44 Z" fill="{G}"/>
<rect x="47" y="58" width="6" height="6" fill="{BR}"/>
<path d="M30 30 Q36 20 46 18" fill="none" stroke="{W}" stroke-width="3.5" stroke-linecap="round"/>
<g fill="{W}" stroke="none"><circle cx="30" cy="44" r="2"/><circle cx="70" cy="34" r="2"/><circle cx="64" cy="22" r="1.8"/><circle cx="36" cy="54" r="1.6"/><circle cx="74" cy="50" r="1.8"/></g>
<path d="M26 74 L74 74 L82 94 L18 94 Z" fill="{BR}"/>
<rect x="23" y="78" width="54" height="7" fill="{R}"/>
'''

I["Cardinal"] = f'''
<path d="M6 84 Q50 74 94 78" fill="none" stroke="{DBR}" stroke-width="6" stroke-linecap="round"/>
<path d="M34 64 L10 78 L14 86 L40 72 Z" fill="{DR}"/>
<path d="M28 64 Q30 40 52 38 Q70 38 72 50 Q74 66 62 74 Q46 82 28 64 Z" fill="{R}"/>
<path d="M54 34 L58 12 L72 34 Z" fill="{R}"/>
<circle cx="62" cy="42" r="14" fill="{R}"/>
<path d="M64 36 L82 42 L70 54 Q60 50 64 36 Z" fill="{INK}"/>
<path d="M72 40 L88 46 L72 52 Z" fill="{ORANGE}"/>
<circle cx="66" cy="41" r="2" fill="{W}" stroke="none"/>
<path d="M36 58 Q50 48 60 60 Q50 70 36 58 Z" fill="{DR}"/>
<path d="M46 76 L44 82 M56 74 L56 80" stroke-width="3"/>
'''

I["Mouse"] = f'''
<path d="M24 76 Q4 76 8 58 Q10 50 18 52" fill="none" stroke="{PINK}" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="46" cy="70" rx="27" ry="18" fill="{GRAY}"/>
<circle cx="60" cy="38" r="10" fill="{GRAY}"/><circle cx="60" cy="38" r="5.5" fill="{PINK}" stroke="none"/>
<circle cx="82" cy="40" r="9" fill="{GRAY}"/><circle cx="82" cy="40" r="5" fill="{PINK}" stroke="none"/>
<path d="M54 50 Q58 38 72 40 Q86 44 92 58 Q84 66 70 66 Q56 64 54 50 Z" fill="{GRAY}"/>
<circle cx="92" cy="58" r="3.5" fill="{PINK}"/>
<circle cx="74" cy="51" r="2.6" fill="{INK}" stroke="none"/>
<path d="M86 62 L98 64 M86 64 L96 70" stroke-width="1.5"/>
<path d="M34 88 L38 82 M58 88 L56 82" stroke-width="3"/>
<path d="M46 30 L56 6 L70 32 Z" fill="{R}"/><rect x="44" y="28" width="30" height="7" rx="3.5" fill="{W}" transform="rotate(8 59 31)"/><circle cx="56" cy="6" r="4" fill="{W}"/>
'''

I["Gifts"] = f'''
<rect x="12" y="46" width="48" height="42" fill="{R}"/>
<rect x="8" y="36" width="56" height="13" fill="{R}"/>
<rect x="31" y="36" width="10" height="52" fill="{GOLD}"/>
<path d="M36 36 Q20 18 18 30 Q18 38 36 36 Z" fill="{GOLD}"/><path d="M36 36 Q52 18 54 30 Q54 38 36 36 Z" fill="{GOLD}"/>
<rect x="60" y="60" width="30" height="28" fill="{G}"/>
<rect x="56" y="53" width="38" height="10" fill="{G}"/>
<rect x="71" y="53" width="8" height="35" fill="{W}"/>
<path d="M75 53 Q64 40 62 48 Q62 54 75 53 Z" fill="{W}"/><path d="M75 53 Q86 40 88 48 Q88 54 75 53 Z" fill="{W}"/>
'''

_bell = (f'<path d="M0 -26 Q-17 -25 -17 -2 L-17 9 Q-17 15 -23 19 L23 19 Q17 15 17 9 L17 -2 Q17 -25 0 -26 Z" fill="{GOLD}"/>'
         f'<circle cx="0" cy="23" r="5" fill="{GOLD}"/><path d="M-14 6 L14 6" fill="none" stroke="#B8860B" stroke-width="2"/>')
I["Bells"] = f'''
<g transform="translate(33,58) rotate(-18)">{_bell}</g>
<g transform="translate(67,58) rotate(18)">{_bell}</g>
{holly_leaf(50,26,-160,0.7)}{holly_leaf(50,26,-20,0.7)}
<path d="M50 26 Q34 8 28 18 Q26 28 50 26 Z" fill="{R}"/><path d="M50 26 Q66 8 72 18 Q74 28 50 26 Z" fill="{R}"/>
<circle cx="50" cy="26" r="5" fill="{DR}"/>
'''

_wl = "".join(
    f'<ellipse cx="{50 + 30*math.cos(math.radians(a)):.1f}" cy="{50 + 30*math.sin(math.radians(a)):.1f}" rx="8" ry="4" '
    f'transform="rotate({a+60} {50 + 30*math.cos(math.radians(a)):.1f} {50 + 30*math.sin(math.radians(a)):.1f})" fill="{G}" stroke-width="1.2"/>'
    for a in range(0, 360, 30))
_wb = "".join(berries(round(50 + 30*math.cos(math.radians(a)), 1), round(52 + 30*math.sin(math.radians(a)), 1), 3.2) for a in (200, 270, 340, 30, 150))
I["Wreath"] = f'''
<path d="M50 10 A40 40 0 1 0 50.01 10 Z M50 30 A20 20 0 1 1 49.99 30 Z" fill="{DG}" fill-rule="evenodd"/>
{_wl}{_wb}
<path d="M50 84 Q32 70 28 80 Q28 92 50 84 Z" fill="{R}"/><path d="M50 84 Q68 70 72 80 Q72 92 50 84 Z" fill="{R}"/>
<path d="M47 86 L40 98 L46 97 L50 88 Z M53 86 L60 98 L54 97 L50 88 Z" fill="{R}"/>
<circle cx="50" cy="84" r="5" fill="{DR}"/>
'''

I["Rocking Horse"] = f'''
<path d="M8 76 Q50 100 92 76" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
<path d="M8 76 Q50 100 92 76" fill="none" stroke="{R}" stroke-width="5" stroke-linecap="round"/>
<path d="M32 60 L24 84 M40 60 L38 90 M62 60 L62 90 M70 58 L76 84" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M32 60 L24 84 M40 60 L38 90 M62 60 L62 90 M70 58 L76 84" stroke="{LBR}" stroke-width="3.5" stroke-linecap="round"/>
<path d="M30 46 Q12 44 14 66" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M30 46 Q12 44 14 66" fill="none" stroke="{DBR}" stroke-width="3.5" stroke-linecap="round"/>
<ellipse cx="50" cy="54" rx="24" ry="11" fill="{LBR}"/>
<path d="M62 50 L70 26 Q72 16 82 18 L94 28 Q96 34 90 36 L80 34 L76 52 Z" fill="{LBR}"/>
<path d="M70 24 Q62 34 62 48 L66 48 Q66 36 74 26 Z" fill="{DBR}"/>
<circle cx="80" cy="26" r="2.2" fill="{INK}" stroke="none"/>
<path d="M40 43 Q50 38 60 43 L58 58 L42 58 Z" fill="{R}"/>
'''

I["Christmas Tree"] = f'''
<rect x="43" y="80" width="14" height="14" fill="{BR}"/>
<path d="M50 44 L90 82 L10 82 Z" fill="{G}"/>
<path d="M50 28 L82 62 L18 62 Z" fill="{G}"/>
<path d="M50 14 L74 42 L26 42 Z" fill="{G}"/>
<polygon points="{star_pts(50,12,11,4.5)}" fill="{GOLD}"/>
<circle cx="40" cy="36" r="3.5" fill="{R}"/><circle cx="58" cy="54" r="3.5" fill="{GOLD}"/><circle cx="34" cy="58" r="3.5" fill="{BLUE}"/>
<circle cx="64" cy="74" r="3.5" fill="{R}"/><circle cx="28" cy="76" r="3.5" fill="{GOLD}"/><circle cx="48" cy="70" r="3.5" fill="{BLUE}"/>
'''

_arm = ('<path d="M50 50 L50 10 M50 22 L41 14 M50 22 L59 14 M50 34 L40 27 M50 34 L60 27"/>')
_flake = "".join(f'<g transform="rotate({a} 50 50)">{_arm}</g>' for a in range(0, 360, 60))
I["Snowflake"] = f'''
<g fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{_flake}</g>
<g fill="none" stroke="{BLUE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{_flake}</g>
<polygon points="{star_pts(50,50,9,9,6,0)}" fill="{LBLUE}"/>
'''


def _caroler(x, hy, coat, hat):
    return (f'<path d="M{x-14} 94 L{x-12} {hy+20} Q{x} {hy+10} {x+12} {hy+20} L{x+14} 94 Z" fill="{coat}"/>'
            f'<circle cx="{x}" cy="{hy}" r="11" fill="{SKIN}"/>{hat}'
            f'<ellipse cx="{x}" cy="{hy+5}" rx="3" ry="3.6" fill="{INK}" stroke="none"/>'
            f'<circle cx="{x-4}" cy="{hy-1}" r="1.6" fill="{INK}" stroke="none"/><circle cx="{x+4}" cy="{hy-1}" r="1.6" fill="{INK}" stroke="none"/>')


I["Carolers"] = f'''
{_caroler(24, 50, G, f'<path d="M13 47 Q14 34 24 34 Q34 34 35 47 Z" fill="{R}"/><circle cx="24" cy="33" r="4" fill="{W}"/>')}
{_caroler(76, 50, BLUE, f'<path d="M65 47 Q66 34 76 34 Q86 34 87 47 Z" fill="{G}"/><circle cx="76" cy="33" r="4" fill="{W}"/>')}
{_caroler(50, 44, R, f'<rect x="38" y="33" width="24" height="4" fill="{INK}"/><rect x="42" y="18" width="16" height="16" fill="{INK}"/>')}
<path d="M38 70 L50 66 L62 70 L62 82 L50 78 L38 82 Z" fill="{INK}"/><path d="M50 66 L50 78" stroke="{W}" stroke-width="1"/>
<g stroke-width="2.5"><path d="M12 22 L12 8 L20 6 L20 18" fill="none"/></g>
<ellipse cx="9.5" cy="22" rx="4" ry="3" fill="{INK}"/><ellipse cx="17.5" cy="19" rx="4" ry="3" fill="{INK}"/>
<path d="M84 20 L84 6 Q90 8 92 14" fill="none" stroke-width="2.5"/><ellipse cx="81.5" cy="20" rx="4" ry="3" fill="{INK}"/>
'''

I["Gingerbread Man"] = f'''
<path d="M38 38 L20 43 Q11 47 15 56 Q19 61 28 57 L38 52 L36 68 L25 85 Q22 94 31 95 Q38 96 42 87 L50 75 L58 87 Q62 96 69 95 Q78 94 75 85 L64 68 L62 52 L72 57 Q81 61 85 56 Q89 47 80 43 L62 38 Z" fill="#B8682A"/>
<circle cx="50" cy="24" r="16" fill="#B8682A"/>
<g fill="none" stroke="{W}" stroke-width="2.5" stroke-linecap="round">
<path d="M20 48 Q22 52 20 56 M80 48 Q78 52 80 56 M28 86 Q32 88 36 86 M64 86 Q68 88 72 86"/>
<path d="M43 29 Q50 35 57 29"/></g>
<circle cx="44" cy="20" r="2.6" fill="{INK}" stroke="none"/><circle cx="56" cy="20" r="2.6" fill="{INK}" stroke="none"/>
<circle cx="50" cy="46" r="3.5" fill="{R}"/><circle cx="50" cy="57" r="3.5" fill="{G}"/><circle cx="50" cy="68" r="3.5" fill="{R}"/>
<path d="M42 40 L50 44 L58 40 L58 48 L50 44 L42 48 Z" fill="{G}" stroke-width="1.5"/>
'''

I["Sleigh"] = f'''
<path d="M10 84 L80 84 Q94 84 94 72" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>
<path d="M10 84 L80 84 Q94 84 94 72" fill="none" stroke="{GOLD}" stroke-width="4.5" stroke-linecap="round"/>
<path d="M28 70 L28 84 M66 70 L66 84" stroke-width="4"/>
<rect x="34" y="30" width="18" height="24" fill="{G}"/><rect x="41" y="30" width="4" height="24" fill="{GOLD}" stroke="none"/>
<rect x="50" y="22" width="20" height="32" fill="{BLUE}"/><rect x="58" y="22" width="4" height="32" fill="{W}" stroke="none"/>
<path d="M18 26 Q8 26 10 38 L16 62 Q18 72 30 72 L76 72 Q90 72 92 58 Q94 44 82 44 Q74 44 74 52 L30 52 L26 32 Q24 26 18 26 Z" fill="{R}"/>
<path d="M20 60 L84 60" stroke="{GOLD}" stroke-width="3.5"/>
<circle cx="82" cy="52" r="3.5" fill="{GOLD}"/>
'''

I["Snowman"] = f'''
<path d="M36 46 L14 30 M17 32 L10 34 M17 32 L15 25 M64 46 L86 30 M83 32 L90 34 M83 32 L85 25" stroke="{DBR}" stroke-width="3" stroke-linecap="round"/>
<circle cx="50" cy="74" r="21" fill="{W}"/>
<circle cx="50" cy="47" r="15" fill="{W}"/>
<circle cx="50" cy="25" r="12" fill="{W}"/>
<path d="M38 34 Q50 40 62 34 L62 39 Q50 45 38 39 Z" fill="{R}"/><path d="M56 38 L60 54 L66 52 L61 37 Z" fill="{R}"/>
<rect x="34" y="12" width="32" height="5" fill="{INK}"/><rect x="40" y="2" width="20" height="12" fill="{INK}"/><rect x="40" y="9" width="20" height="3" fill="{R}" stroke="none"/>
<path d="M50 26 L64 29 L50 30 Z" fill="{ORANGE}" stroke-width="1.5"/>
<circle cx="45" cy="22" r="2" fill="{INK}" stroke="none"/><circle cx="55" cy="22" r="2" fill="{INK}" stroke="none"/>
<circle cx="50" cy="48" r="2.4" fill="{INK}" stroke="none"/><circle cx="50" cy="66" r="2.4" fill="{INK}" stroke="none"/><circle cx="50" cy="76" r="2.4" fill="{INK}" stroke="none"/>
'''

_ant = "M40 34 L28 8 M33 20 L16 18 M30 14 L36 4"
I["Reindeer"] = f'''
<g fill="none" stroke-linecap="round"><path d="{_ant}" stroke="{INK}" stroke-width="8"/><path d="{_ant}" stroke="{LBR}" stroke-width="4.5"/>
<g transform="translate(100,0) scale(-1,1)"><path d="{_ant}" stroke="{INK}" stroke-width="8"/><path d="{_ant}" stroke="{LBR}" stroke-width="4.5"/></g></g>
<ellipse cx="27" cy="44" rx="11" ry="5.5" transform="rotate(25 27 44)" fill="{BR}"/>
<ellipse cx="73" cy="44" rx="11" ry="5.5" transform="rotate(-25 73 44)" fill="{BR}"/>
<path d="M34 36 Q50 26 66 36 Q74 60 63 82 Q50 94 37 82 Q26 60 34 36 Z" fill="{BR}"/>
<ellipse cx="50" cy="78" rx="14" ry="11" fill="{LBR}"/>
<circle cx="50" cy="72" r="7.5" fill="{R}"/><circle cx="47.5" cy="69.5" r="2" fill="{W}" stroke="none"/>
<circle cx="42" cy="53" r="3" fill="{INK}" stroke="none"/><circle cx="58" cy="53" r="3" fill="{INK}" stroke="none"/>
'''

_cc = "M60 92 L60 34 Q60 12 44 12 Q28 12 28 30"
I["Candy Cane"] = f'''
<path d="{_cc}" fill="none" stroke="{INK}" stroke-width="19" stroke-linecap="round"/>
<path d="{_cc}" fill="none" stroke="{W}" stroke-width="14" stroke-linecap="round"/>
<path d="{_cc}" fill="none" stroke="{R}" stroke-width="14" stroke-dasharray="8 8"/>
{holly_leaf(62,56,160,0.55)}{holly_leaf(62,56,20,0.55)}{berries(62,58,3.6)}
'''

I["Stocking"] = f'''
<path d="M36 22 L66 22 L66 58 L84 70 Q94 80 87 89 Q80 97 67 90 L40 75 Q33 70 35 62 Z" fill="{R}"/>
<path d="M66 82 Q72 76 82 74 Q92 80 87 89 Q80 97 67 90 Z" fill="{W}"/>
<path d="M36 62 Q34 72 42 76 L50 80 Q50 70 44 64 Z" fill="{W}"/>
<path d="M40 40 L62 40 M40 48 L62 48" stroke="{G}" stroke-width="4"/>
<rect x="31" y="10" width="40" height="16" rx="4" fill="{W}"/>
<path d="M71 14 Q80 12 82 4" fill="none" stroke-width="2.5"/>
'''

I["Star"] = f'''
<polygon points="{star_pts(50,54,42,18)}" fill="{GOLD}" stroke-width="3"/>
<polygon points="{star_pts(50,54,24,10)}" fill="#FFD866" stroke="none"/>
<path d="M14 14 L14 26 M8 20 L20 20 M86 10 L86 20 M81 15 L91 15 M88 84 L88 94 M83 89 L93 89" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
'''

I["Ornament"] = f'''
<circle cx="50" cy="12" r="6" fill="none" stroke-width="3"/>
<circle cx="50" cy="60" r="33" fill="{R}"/>
<path d="M18 52 L26 60 L34 52 L42 60 L50 52 L58 60 L66 52 L74 60 L82 52 L83 66 L74 74 L66 66 L58 74 L50 66 L42 74 L34 66 L26 74 L17 66 Z" fill="{GOLD}" stroke-width="2"/>
<path d="M30 40 Q36 32 46 30" fill="none" stroke="{W}" stroke-width="4" stroke-linecap="round"/>
<rect x="40" y="18" width="20" height="12" rx="2" fill="{GOLD}"/>
'''

I["Candle"] = f'''
<ellipse cx="50" cy="88" rx="34" ry="8" fill="{GOLD}"/>
<rect x="37" y="40" width="26" height="46" fill="{R}"/>
<path d="M37 40 L63 40 L63 50 Q60 56 57 50 L57 46 Q54 44 52 48 L52 54 Q48 60 45 54 L45 46 Q41 46 37 50 Z" fill="#F05A68" stroke="none"/>
<path d="M50 40 L50 34" stroke-width="2.5"/>
<path d="M50 8 Q62 22 58 30 Q54 37 50 37 Q42 36 42 29 Q42 20 50 8 Z" fill="{ORANGE}"/>
<path d="M50 18 Q56 26 54 31 Q52 34 50 34 Q46 33 46 30 Q46 24 50 18 Z" fill="{GOLD}" stroke="none"/>
{holly_leaf(36,84,190,0.55)}{holly_leaf(64,84,-10,0.55)}{berries(50,86,3.5)}
'''

I["Mitten"] = f'''
<path d="M32 76 L32 60 Q18 62 15 52 Q13 40 30 42 L30 30 Q30 10 50 10 Q72 10 72 32 L72 76 Z" fill="{R}"/>
<path d="M33 38 L42 32 L51 38 L60 32 L69 38 M33 50 L42 44 L51 50 L60 44 L69 50" fill="none" stroke="{W}" stroke-width="3"/>
<rect x="28" y="72" width="48" height="18" rx="4" fill="{W}"/>
<path d="M36 76 L36 86 M44 76 L44 86 M52 76 L52 86 M60 76 L60 86 M68 76 L68 86" stroke="#CFCFCF" stroke-width="2"/>
'''

I["Hot Cocoa"] = f'''
<path d="M34 6 Q28 14 34 20 Q40 26 34 32 M52 4 Q46 12 52 18 Q58 24 52 30" fill="none" stroke="#9AA0AA" stroke-width="3" stroke-linecap="round"/>
<path d="M70 50 Q90 50 90 64 Q90 78 70 78" fill="none" stroke="{INK}" stroke-width="12"/>
<path d="M70 50 Q90 50 90 64 Q90 78 70 78" fill="none" stroke="{R}" stroke-width="7"/>
<path d="M20 38 L72 38 L68 86 Q68 92 60 92 L32 92 Q24 92 24 86 Z" fill="{R}"/>
<ellipse cx="46" cy="38" rx="26" ry="6" fill="#6B3B1A"/>
<rect x="34" y="30" width="9" height="8" rx="2" fill="{W}" transform="rotate(-12 38 34)"/><rect x="47" y="31" width="9" height="8" rx="2" fill="{W}" transform="rotate(10 51 35)"/>
<path d="M46 74 C46 74 34 66 36 59 C38 54 44 55 46 60 C48 55 54 54 56 59 C58 66 46 74 46 74 Z" fill="{W}" stroke="none"/>
'''

I["Holly"] = f'''
{holly_leaf(50,56,-150,1.05)}{holly_leaf(50,56,-30,1.05)}{holly_leaf(50,56,90,0.95, DG)}
<circle cx="42" cy="56" r="7" fill="{R}"/><circle cx="58" cy="56" r="7" fill="{R}"/><circle cx="50" cy="46" r="7" fill="{R}"/>
<circle cx="40" cy="54" r="2" fill="{W}" stroke="none"/><circle cx="56" cy="54" r="2" fill="{W}" stroke="none"/><circle cx="48" cy="44" r="2" fill="{W}" stroke="none"/>
'''

I["Elf"] = f'''
<path d="M30 56 L12 44 L32 68 Z" fill="{SKIN}"/><path d="M70 56 L88 44 L68 68 Z" fill="{SKIN}"/>
<path d="M24 94 L32 78 L40 86 L50 78 L60 86 L68 78 L76 94 Z" fill="{G}"/>
<circle cx="50" cy="60" r="21" fill="{SKIN}"/>
<path d="M28 46 Q34 16 76 8 Q64 26 72 46 Z" fill="{G}"/>
<circle cx="78" cy="9" r="6" fill="{GOLD}"/>
<rect x="25" y="40" width="50" height="10" rx="4" fill="{R}"/>
<circle cx="43" cy="58" r="2.5" fill="{INK}" stroke="none"/><circle cx="57" cy="58" r="2.5" fill="{INK}" stroke="none"/>
<circle cx="38" cy="66" r="4" fill="{PINK}" stroke="none"/><circle cx="62" cy="66" r="4" fill="{PINK}" stroke="none"/>
<path d="M43 69 Q50 75 57 69" fill="none" stroke-width="2.5" stroke-linecap="round"/>
'''

I["Nutcracker"] = f'''
<rect x="36" y="78" width="12" height="16" fill="{BLUE}"/><rect x="52" y="78" width="12" height="16" fill="{BLUE}"/>
<rect x="33" y="90" width="16" height="6" rx="2" fill="{INK}"/><rect x="51" y="90" width="16" height="6" rx="2" fill="{INK}"/>
<rect x="24" y="52" width="9" height="24" rx="4" fill="{R}"/><rect x="67" y="52" width="9" height="24" rx="4" fill="{R}"/>
<rect x="32" y="50" width="36" height="30" fill="{R}"/>
<rect x="32" y="70" width="36" height="5" fill="{INK}"/>
<circle cx="50" cy="57" r="2" fill="{GOLD}"/><circle cx="50" cy="64" r="2" fill="{GOLD}"/>
<rect x="36" y="28" width="28" height="22" fill="{SKIN}"/>
<path d="M36 40 Q50 36 64 40 L64 50 L36 50 Z" fill="{W}"/>
<path d="M40 41 L60 41" stroke-width="2.5"/>
<rect x="34" y="4" width="32" height="26" fill="{INK}"/>
<rect x="34" y="22" width="32" height="5" fill="{GOLD}" stroke="none"/>
<polygon points="{star_pts(50,13,5,2.2)}" fill="{GOLD}" stroke="none"/>
<circle cx="44" cy="34" r="2" fill="{INK}" stroke="none"/><circle cx="56" cy="34" r="2" fill="{INK}" stroke="none"/>
<circle cx="40" cy="38" r="2.5" fill="{PINK}" stroke="none"/><circle cx="60" cy="38" r="2.5" fill="{PINK}" stroke="none"/>
'''

I["Penguin"] = f'''
<path d="M36 90 L26 96 L42 96 Z M64 90 L74 96 L58 96 Z" fill="{ORANGE}"/>
<ellipse cx="50" cy="58" rx="25" ry="35" fill="{INK}"/>
<path d="M27 50 Q12 66 22 74" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M73 50 Q88 66 78 74" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<ellipse cx="50" cy="66" rx="17" ry="25" fill="{W}"/>
<path d="M50 44 Q36 42 34 32 Q34 22 44 24 Q50 26 50 30 Q50 26 56 24 Q66 22 66 32 Q64 42 50 44 Z" fill="{W}"/>
<circle cx="43" cy="32" r="2.4" fill="{INK}" stroke="none"/><circle cx="57" cy="32" r="2.4" fill="{INK}" stroke="none"/>
<path d="M45 37 L55 37 L50 43 Z" fill="{ORANGE}" stroke-width="1.5"/>
<path d="M30 46 Q50 54 70 46 L70 52 Q50 60 30 52 Z" fill="{R}"/><path d="M62 52 L66 66 L72 64 L68 50 Z" fill="{R}"/>
<path d="M30 24 Q34 4 56 2 L76 10 Q66 8 70 24 Z" fill="{R}"/><rect x="27" y="20" width="46" height="8" rx="4" fill="{W}"/><circle cx="77" cy="11" r="5" fill="{W}"/>
'''

_drops = "".join(f'<circle cx="{x}" cy="54" r="3.5" fill="{W}" stroke="none"/>' for x in (24, 34, 44, 56, 66, 76))
I["Gingerbread House"] = f'''
<rect x="64" y="14" width="12" height="22" fill="#B8682A"/><rect x="62" y="10" width="16" height="6" rx="3" fill="{W}"/>
<rect x="18" y="48" width="64" height="44" fill="#B8682A"/>
<path d="M8 54 L50 16 L92 54 Z" fill="{W}"/>
<path d="M18 54 L50 26 L82 54 Z" fill="#8E4E1E" stroke="none"/>
{_drops}
<path d="M42 92 L42 72 Q42 64 50 64 Q58 64 58 72 L58 92 Z" fill="{R}"/>
<rect x="24" y="64" width="12" height="12" fill="{GOLD}"/><rect x="64" y="64" width="12" height="12" fill="{GOLD}"/>
<path d="M30 64 L30 76 M24 70 L36 70 M70 64 L70 76 M64 70 L76 70" stroke-width="1.8"/>
<circle cx="50" cy="40" r="5" fill="{G}"/><circle cx="26" cy="84" r="3.5" fill="{G}"/><circle cx="74" cy="84" r="3.5" fill="{R}"/><circle cx="36" cy="44" r="3" fill="{R}"/><circle cx="64" cy="44" r="3" fill="{R}"/>
'''

I["Angel"] = f'''
<path d="M44 44 Q16 26 8 40 Q6 58 40 62 Z" fill="{LBLUE}"/>
<path d="M56 44 Q84 26 92 40 Q94 58 60 62 Z" fill="{LBLUE}"/>
<path d="M50 38 L76 94 L24 94 Z" fill="#FFF3C4"/>
<path d="M38 66 L62 66" stroke="{GOLD}" stroke-width="3"/>
<path d="M34 36 Q30 16 50 14 Q70 16 66 36 Q66 46 60 48 L40 48 Q34 46 34 36 Z" fill="{GOLD}"/>
<circle cx="50" cy="32" r="12" fill="{SKIN}"/>
<ellipse cx="50" cy="8" rx="15" ry="4.5" fill="none" stroke="{GOLD}" stroke-width="4"/>
<path d="M44 32 Q46 34 48 32 M52 32 Q54 34 56 32" fill="none" stroke-width="1.8"/>
<path d="M46 38 Q50 41 54 38" fill="none" stroke-width="1.8"/>
<circle cx="50" cy="56" r="6" fill="{SKIN}"/>
'''

I["Teddy Bear"] = f'''
<circle cx="28" cy="20" r="10" fill="#A6672E"/><circle cx="72" cy="20" r="10" fill="#A6672E"/>
<circle cx="28" cy="20" r="5" fill="{LBR}" stroke="none"/><circle cx="72" cy="20" r="5" fill="{LBR}" stroke="none"/>
<ellipse cx="22" cy="66" rx="9" ry="14" transform="rotate(25 22 66)" fill="#A6672E"/><ellipse cx="78" cy="66" rx="9" ry="14" transform="rotate(-25 78 66)" fill="#A6672E"/>
<ellipse cx="50" cy="72" rx="24" ry="22" fill="#A6672E"/>
<ellipse cx="50" cy="76" rx="13" ry="13" fill="{LBR}" stroke="none"/>
<circle cx="32" cy="90" r="9" fill="#A6672E"/><circle cx="68" cy="90" r="9" fill="#A6672E"/>
<circle cx="50" cy="34" r="21" fill="#A6672E"/>
<ellipse cx="50" cy="42" rx="10" ry="8" fill="{LBR}"/>
<ellipse cx="50" cy="38.5" rx="4" ry="3" fill="{INK}"/>
<path d="M46 45 Q50 48 54 45" fill="none" stroke-width="1.8"/>
<circle cx="42" cy="30" r="2.5" fill="{INK}" stroke="none"/><circle cx="58" cy="30" r="2.5" fill="{INK}" stroke="none"/>
<path d="M50 56 L38 50 L38 62 Z M50 56 L62 50 L62 62 Z" fill="{R}"/><circle cx="50" cy="56" r="3.5" fill="{DR}"/>
'''

I["Drum"] = f'''
<path d="M24 8 L56 36 M76 8 L44 36" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M24 8 L56 36 M76 8 L44 36" stroke="{LBR}" stroke-width="3.5" stroke-linecap="round"/>
<circle cx="24" cy="8" r="5" fill="{W}"/><circle cx="76" cy="8" r="5" fill="{W}"/>
<path d="M16 46 L16 80 Q50 96 84 80 L84 46 Z" fill="{R}"/>
<path d="M16 52 L30 80 L44 56 L56 88 L70 56 L84 80" fill="none" stroke="{GOLD}" stroke-width="3"/>
<path d="M16 78 Q50 94 84 78 L84 84 Q50 100 16 84 Z" fill="{W}"/>
<ellipse cx="50" cy="46" rx="34" ry="11" fill="#F6EBD6"/>
<path d="M16 46 Q50 60 84 46" fill="none" stroke="{W}" stroke-width="0"/>
'''

I["Milk & Cookies"] = f'''
<path d="M14 18 L46 18 L42 90 L18 90 Z" fill="{LBLUE}"/>
<path d="M15.5 34 L44.5 34 L42 90 L18 90 Z" fill="{W}"/>
<ellipse cx="66" cy="86" rx="31" ry="8" fill="{BLUE}"/>
<ellipse cx="66" cy="80" rx="24" ry="8" fill="#C98A4B"/>
<ellipse cx="66" cy="72" rx="24" ry="8" fill="#C98A4B"/>
<circle cx="70" cy="50" r="19" fill="#C98A4B"/>
<g fill="{DBR}" stroke="none"><circle cx="62" cy="44" r="2.8"/><circle cx="74" cy="40" r="2.5"/><circle cx="78" cy="54" r="2.8"/><circle cx="66" cy="58" r="2.4"/><circle cx="58" cy="72" r="2.2"/><circle cx="74" cy="72" r="2.2"/></g>
'''

_bricks = "".join(f'<path d="M10 {y} L90 {y}" stroke="#7E2A1E" stroke-width="1.5"/>' for y in (38, 52, 66, 80))
I["Fireplace"] = f'''
<rect x="10" y="26" width="80" height="66" fill="#B4483A"/>
{_bricks}
<path d="M26 92 L26 58 Q26 46 50 46 Q74 46 74 58 L74 92 Z" fill="{INK}"/>
<path d="M36 86 L64 86" stroke="{DBR}" stroke-width="6" stroke-linecap="round"/>
<path d="M36 84 Q30 70 40 60 Q40 70 46 70 Q42 58 52 50 Q52 62 58 64 Q60 58 64 58 Q70 70 64 84 Z" fill="{ORANGE}"/>
<path d="M42 84 Q40 76 46 70 Q48 76 52 76 Q54 70 58 70 Q62 78 58 84 Z" fill="{GOLD}" stroke="none"/>
<rect x="4" y="18" width="92" height="10" rx="2" fill="{BR}"/>
<path d="M22 28 L22 38 L28 40 L28 28 Z M72 28 L72 40 L78 38 L78 28 Z" fill="{G}" stroke-width="1.5"/>
'''

I["Mistletoe"] = f'''
<path d="M50 24 Q46 50 34 68 M50 24 Q54 50 66 70 M50 24 L50 72" fill="none" stroke="{DG}" stroke-width="3"/>
<ellipse cx="30" cy="56" rx="13" ry="6" transform="rotate(-35 30 56)" fill="{G}"/>
<ellipse cx="70" cy="58" rx="13" ry="6" transform="rotate(35 70 58)" fill="{G}"/>
<ellipse cx="40" cy="44" rx="12" ry="5.5" transform="rotate(-60 40 44)" fill="{DG}"/>
<ellipse cx="60" cy="44" rx="12" ry="5.5" transform="rotate(60 60 44)" fill="{DG}"/>
<ellipse cx="42" cy="76" rx="12" ry="5.5" transform="rotate(-70 42 76)" fill="{G}"/>
<ellipse cx="58" cy="78" rx="12" ry="5.5" transform="rotate(70 58 78)" fill="{G}"/>
<g fill="{W}"><circle cx="34" cy="70" r="4.5"/><circle cx="42" cy="66" r="4.5"/><circle cx="66" cy="72" r="4.5"/><circle cx="58" cy="66" r="4.5"/><circle cx="50" cy="74" r="4.5"/><circle cx="50" cy="84" r="4.5"/></g>
<path d="M50 22 Q30 4 24 16 Q24 28 50 22 Z" fill="{R}"/><path d="M50 22 Q70 4 76 16 Q76 28 50 22 Z" fill="{R}"/>
<circle cx="50" cy="22" r="5" fill="{DR}"/>
'''

_pet = "".join(f'<ellipse cx="50" cy="26" rx="10" ry="22" transform="rotate({a} 50 50)" fill="{R}"/>' for a in range(0, 360, 60))
_pet2 = "".join(f'<ellipse cx="50" cy="33" rx="7" ry="15" transform="rotate({a} 50 50)" fill="{DR}"/>' for a in range(30, 390, 60))
I["Poinsettia"] = f'''
{"".join(f'<ellipse cx="50" cy="16" rx="9" ry="16" transform="rotate({a} 50 50)" fill="{G}"/>' for a in (30, 150, 270))}
{_pet}{_pet2}
<g fill="{GOLD}"><circle cx="50" cy="50" r="3.5"/><circle cx="44" cy="46" r="3"/><circle cx="56" cy="46" r="3"/><circle cx="45" cy="55" r="3"/><circle cx="55" cy="55" r="3"/></g>
'''

I["Ice Skate"] = f'''
<path d="M30 74 L30 84 M44 74 L44 84 M70 74 L70 84" stroke-width="4"/>
<path d="M14 84 L84 84 Q94 84 92 78" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>
<path d="M14 84 L84 84 Q94 84 92 78" fill="none" stroke="#C9CED6" stroke-width="4.5" stroke-linecap="round"/>
<path d="M28 12 L54 12 L54 52 L78 58 Q90 62 88 74 L26 74 Q22 74 24 66 Z" fill="{W}"/>
<path d="M24 66 L88 66 Q90 70 88 74 L26 74 Q22 74 24 66 Z" fill="#E7E7EC"/>
<path d="M38 20 L50 26 M50 20 L38 26 M38 30 L50 36 M50 30 L38 36 M38 40 L52 46 M52 40 L38 46" stroke="{R}" stroke-width="2.5"/>
<circle cx="30" cy="12" r="7" fill="{R}"/><circle cx="40" cy="8" r="5.5" fill="{R}"/>
'''

I["Lantern"] = f'''
<circle cx="50" cy="9" r="6" fill="none" stroke-width="3"/>
<rect x="30" y="30" width="40" height="50" fill="#FFE07A"/>
<path d="M50 46 Q58 56 55 62 Q52 66 50 66 Q45 66 45 62 Q44 56 50 46 Z" fill="{ORANGE}"/>
<rect x="44" y="66" width="12" height="12" fill="{W}"/>
<path d="M30 30 L30 80 M70 30 L70 80 M50 30 L50 44" stroke="{INK}" stroke-width="3"/>
<path d="M24 32 L50 14 L76 32 Z" fill="{INK}"/>
<rect x="24" y="80" width="52" height="9" rx="2" fill="{INK}"/>
{holly_leaf(50,20,200,0.5)}{holly_leaf(50,20,-20,0.5)}{berries(50,22,3.2)}
'''

I["Scarf"] = f'''
<path d="M56 48 L70 46 L76 86 L62 88 Z" fill="{R}"/>
<path d="M58 58 L72 56 M60 70 L74 68" stroke="{G}" stroke-width="5"/>
<path d="M64 88 L64 96 M68 87 L69 95 M72 87 L73 94" stroke-width="2"/>
<path d="M42 50 L56 52 L46 92 L32 88 Z" fill="{R}"/>
<path d="M42 62 L54 64 M38 76 L52 78" stroke="{G}" stroke-width="5"/>
<path d="M34 90 L32 97 M38 91 L37 98 M42 92 L42 99" stroke-width="2"/>
<path d="M16 26 Q50 50 84 26 L84 42 Q50 66 16 42 Z" fill="{R}"/>
<path d="M16 34 Q50 58 84 34" fill="none" stroke="{G}" stroke-width="5"/>
<ellipse cx="50" cy="50" rx="10" ry="8" fill="{DR}"/>
'''

I["North Pole"] = f'''
<ellipse cx="50" cy="90" rx="38" ry="8" fill="{W}"/>
<path d="M50 88 L50 24" stroke="{INK}" stroke-width="15" stroke-linecap="butt"/>
<path d="M50 87 L50 25" stroke="{W}" stroke-width="10"/>
<path d="M50 87 L50 25" stroke="{R}" stroke-width="10" stroke-dasharray="7 7"/>
<circle cx="50" cy="18" r="8" fill="{GOLD}"/>
<g transform="rotate(-8 50 46)"><rect x="12" y="36" width="76" height="22" rx="3" fill="{LBR}"/>
<text x="50" y="52" font-family="Archivo Black, sans-serif" font-size="8.6" text-anchor="middle" fill="{INK}" stroke="none">NORTH POLE</text></g>
'''

_swirl = "".join(
    f'<path d="M50 50 L{50+22*math.cos(math.radians(a)):.1f} {50+22*math.sin(math.radians(a)):.1f} A22 22 0 0 1 {50+22*math.cos(math.radians(a+30)):.1f} {50+22*math.sin(math.radians(a+30)):.1f} Z" fill="{R}" stroke="none"/>'
    for a in range(0, 360, 60))
I["Peppermint"] = f'''
<path d="M26 50 L6 32 Q2 50 6 68 Z" fill="{PINK}"/>
<path d="M74 50 L94 32 Q98 50 94 68 Z" fill="{PINK}"/>
<circle cx="50" cy="50" r="25" fill="{W}"/>
{_swirl}
<circle cx="50" cy="50" r="25" fill="none" stroke-width="2.5"/>
<path d="M36 38 Q40 32 46 30" fill="none" stroke="{W}" stroke-width="3" stroke-linecap="round"/>
'''


def _lights():
    p0, p1, p2 = (4, 24), (50, 78), (96, 24)
    out = [f'<path d="M4 24 Q50 78 96 24" fill="none" stroke="{DG}" stroke-width="3.5"/>']
    cols = [R, GOLD, BLUE, G, PINK]
    for i, t in enumerate((0.16, 0.33, 0.5, 0.67, 0.84)):
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t**2*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t**2*p2[1]
        dx = 2*(1-t)*(p1[0]-p0[0]) + 2*t*(p2[0]-p1[0])
        dy = 2*(1-t)*(p1[1]-p0[1]) + 2*t*(p2[1]-p1[1])
        ang = math.degrees(math.atan2(dy, dx))
        out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
                   f'<rect x="-4.5" y="0" width="9" height="8" rx="1.5" fill="#7A7F88"/>'
                   f'<path d="M-7 8 Q-11 22 0 32 Q11 22 7 8 Z" fill="{cols[i]}"/>'
                   f'<path d="M-3 13 Q-5 19 -2 24" fill="none" stroke="{W}" stroke-width="2" stroke-linecap="round"/></g>')
    return "".join(out)


I["Christmas Lights"] = _lights()

# ---------- Christ-centered additions ----------
PURPLE, ROBE_BLUE = "#7A4BA8", "#5B8FD0"
GLOW = "#FFF2B8"

I["Peace"] = f'''
<circle cx="50" cy="50" r="44" fill="#EAF4FB" stroke="none"/>
<path d="M86 46 Q80 64 66 80" fill="none" stroke="{DG}" stroke-width="3"/>
<ellipse cx="80" cy="58" rx="7" ry="3.2" transform="rotate(-55 80 58)" fill="{G}" stroke-width="1.5"/>
<ellipse cx="72" cy="70" rx="7" ry="3.2" transform="rotate(-30 72 70)" fill="{G}" stroke-width="1.5"/>
<ellipse cx="86" cy="66" rx="6" ry="3" transform="rotate(20 86 66)" fill="{G}" stroke-width="1.5"/>
<circle cx="76" cy="76" r="3" fill="{DG}" stroke-width="1.2"/>
<path d="M18 58 Q28 42 50 46 L66 38 Q74 32 80 38 L86 42 L80 46 Q76 58 62 64 Q44 74 26 68 L8 74 Q10 64 18 58 Z" fill="{W}"/>
<path d="M36 52 Q40 20 66 10 Q64 32 56 52 Z" fill="{W}"/>
<path d="M44 46 Q48 32 58 24 M50 48 Q54 36 62 30" fill="none" stroke="#B9C7D3" stroke-width="2"/>
<path d="M86 41 L95 43 L86 46 Z" fill="{ORANGE}" stroke-width="1.5"/>
<circle cx="76" cy="40" r="2.2" fill="{INK}" stroke="none"/>
'''

I["Joy"] = f'''
<path d="M16 76 Q50 90 84 76" fill="none" stroke="{G}" stroke-width="4" stroke-linecap="round"/>
<text x="50" y="68" text-anchor="middle" font-family="Archivo Black, sans-serif" font-size="38" fill="{R}" stroke="{INK}" stroke-width="2.2" paint-order="stroke" letter-spacing="1">JOY</text>
{holly_leaf(50,24,-160,0.55)}{holly_leaf(50,24,-20,0.55)}{berries(50,26,3.6)}
<path d="M14 18 L14 28 M9 23 L19 23 M86 14 L86 24 M81 19 L91 19 M90 88 L90 96 M86 92 L94 92" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
'''

I["Gratitude"] = f'''
<path d="M50 4 L50 12 M26 12 L31 19 M74 12 L69 19 M14 32 L22 35 M86 32 L78 35" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
<path d="M50 22 Q42 22 40 32 L34 62 Q32 72 38 80 L50 82 Z" fill="{SKIN}"/>
<path d="M50 22 Q58 22 60 32 L66 62 Q68 72 62 80 L50 82 Z" fill="{SKIN}"/>
<path d="M50 24 L50 80" stroke-width="2"/>
<path d="M42 40 L48 40 M41 48 L48 48 M58 40 L52 40 M59 48 L52 48" stroke="#D9A07E" stroke-width="2"/>
<path d="M32 78 L68 78 L72 96 L28 96 Z" fill="{BLUE}"/>
<path d="M50 78 L50 96" stroke-width="1.8"/>
<path d="M84 60 C84 60 72 52 74 45 C76 40 82 41 84 46 C86 41 92 40 94 45 C96 52 84 60 84 60 Z" fill="{R}" stroke-width="1.8"/>
'''

I["Faith"] = f'''
<path d="M50 34 L50 24 M36 36 L30 26 M64 36 L70 26 M24 42 L14 36 M76 42 L86 36" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
<path d="M46 6 L54 6 L54 12 L60 12 L60 18 L54 18 L54 30 L46 30 L46 18 L40 18 L40 12 L46 12 Z" fill="{GOLD}" stroke-width="1.8"/>
<path d="M6 50 L6 90 Q30 86 50 92 Q70 86 94 90 L94 50 Z" fill="{DR}"/>
<path d="M50 52 Q34 42 10 46 L10 84 Q32 80 50 88 Z" fill="{W}"/>
<path d="M50 52 Q66 42 90 46 L90 84 Q68 80 50 88 Z" fill="{W}"/>
<path d="M18 56 Q30 54 42 58 M18 64 Q30 62 42 66 M18 72 Q30 70 42 74 M58 58 Q70 54 82 56 M58 66 Q70 62 82 64 M58 74 Q70 70 82 72" fill="none" stroke="#B9B9C2" stroke-width="2"/>
<path d="M62 86 L62 98 L66 94 L70 98 L70 85" fill="{R}" stroke-width="1.5"/>
'''

I["Noel"] = f'''
<path d="M60 30 Q78 26 92 10 L92 56 Q78 40 60 38 Z" fill="{GOLD}"/>
<rect x="12" y="30" width="50" height="8" rx="2" fill="{GOLD}"/>
<rect x="6" y="29" width="8" height="10" rx="2" fill="{GOLD}"/>
<rect x="30" y="22" width="5" height="9" fill="{GOLD}" stroke-width="1.8"/><rect x="40" y="22" width="5" height="9" fill="{GOLD}" stroke-width="1.8"/>
<path d="M14 40 L60 40 L58 52 L62 64 L14 64 L18 52 Z" fill="{W}"/>
<path d="M18 40 L10 46 L18 52" fill="{R}"/>
<text x="38" y="58" text-anchor="middle" font-family="Lora, serif" font-weight="700" font-size="15" fill="{R}" stroke="none">Noel</text>
<path d="M70 66 L70 84 M70 66 L80 63 L80 80" fill="none" stroke-width="2.5"/>
<ellipse cx="67" cy="85" rx="4" ry="3" fill="{INK}"/><ellipse cx="77" cy="81" rx="4" ry="3" fill="{INK}"/>
<path d="M30 74 L30 90 Q36 86 38 80" fill="none" stroke-width="2.5"/><ellipse cx="27" cy="90" rx="4" ry="3" fill="{INK}"/>
'''

I["Nativity"] = f'''
<path d="M14 40 L50 16 L86 40 L86 90 L14 90 Z" fill="#EBD2A8"/>
<rect x="12" y="40" width="6" height="50" fill="{BR}"/><rect x="82" y="40" width="6" height="50" fill="{BR}"/>
<path d="M4 44 L50 12 L96 44" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M4 44 L50 12 L96 44" fill="none" stroke="{BR}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
<polygon points="{star_pts(50,8,8,3.2)}" fill="{GOLD}" stroke-width="1.6"/>
<rect x="8" y="86" width="84" height="8" rx="2" fill="{GOLD}"/>
<path d="M20 88 Q22 62 31 56 Q40 62 42 88 Z" fill="{ROBE_BLUE}"/>
<circle cx="31" cy="51" r="7" fill="{SKIN}"/>
<path d="M22 56 Q22 40 31 40 Q40 40 40 56 Q36 47 31 47 Q26 47 22 56 Z" fill="{W}"/>
<path d="M58 88 Q60 60 69 54 Q78 60 80 88 Z" fill="{LBR}"/>
<circle cx="69" cy="49" r="7" fill="{SKIN}"/>
<path d="M63 52 Q69 60 75 52 Q72 56 69 56 Q66 56 63 52 Z" fill="{DBR}" stroke-width="1.2"/>
<path d="M62 47 Q62 40 69 40 Q76 40 76 47 Z" fill="#E8E0D0"/>
<path d="M82 40 L82 88" stroke="{DBR}" stroke-width="3"/>
<path d="M40 76 L60 76 L56 88 L44 88 Z" fill="{BR}"/>
<path d="M40 76 L43 71 L46 76 L49 70 L52 76 L55 70 L58 76 L60 72" fill="{GOLD}" stroke-width="1.5"/>
<circle cx="50" cy="70" r="6" fill="none" stroke="{GOLD}" stroke-width="2"/>
<circle cx="50" cy="71" r="4" fill="{SKIN}" stroke-width="1.5"/>
'''

I["Immanuel"] = f'''
<circle cx="50" cy="52" r="40" fill="{GLOW}" stroke="none"/>
<path d="M50 6 L50 14 M18 22 L24 28 M82 22 L76 28 M6 50 L14 50 M94 50 L86 50" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
<path d="M22 70 L36 94 M36 70 L22 94 M64 70 L78 94 M78 70 L64 94" stroke="{DBR}" stroke-width="5" stroke-linecap="round"/>
<path d="M12 56 L88 56 L80 76 L20 76 Z" fill="{BR}"/>
<path d="M14 58 L19 48 L24 56 L30 46 L36 56 L66 56 L72 46 L78 56 L82 48 L87 58" fill="{GOLD}" stroke-width="1.8"/>
<ellipse cx="54" cy="50" rx="22" ry="9" fill="{W}"/>
<path d="M44 46 Q54 52 66 46 M48 54 Q58 50 70 54" fill="none" stroke="#C9D3DC" stroke-width="1.8"/>
<ellipse cx="32" cy="42" rx="13" ry="12" fill="none" stroke="{GOLD}" stroke-width="3"/>
<circle cx="32" cy="45" r="8.5" fill="{SKIN}"/>
<path d="M27 45 Q29 47 31 45 M34 45 Q36 47 38 45" fill="none" stroke-width="1.5"/>
'''

I["Star of Bethlehem"] = f'''
<path d="M50 44 L30 98 L70 98 Z" fill="{GLOW}" stroke="none"/>
<path d="M50 44 L38 98 M50 44 L62 98" stroke="#F4DC8A" stroke-width="2"/>
<path d="M10 96 Q20 86 30 96 M70 96 Q80 84 92 96" fill="{LBLUE}" stroke-width="2"/>
<polygon points="{star_pts(50,38,34,7,4)}" fill="{GOLD}" stroke-width="2.5"/>
<polygon points="{star_pts(50,38,18,5,4,-45)}" fill="#FFD866" stroke-width="2"/>
<circle cx="50" cy="38" r="5" fill="{W}" stroke="none"/>
<path d="M16 14 L16 24 M11 19 L21 19 M84 12 L84 22 M79 17 L89 17 M88 56 L88 64 M84 60 L92 60" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
'''


def _king(x, hy, robe, beard, gift):
    return (f'<path d="M{x-13} 94 L{x-11} {hy+20} Q{x} {hy+10} {x+11} {hy+20} L{x+13} 94 Z" fill="{robe}"/>'
            f'<path d="M{x-1} {hy+16} L{x+1} {hy+16} L{x+1} 94 L{x-1} 94 Z" fill="{GOLD}" stroke="none"/>'
            f'<circle cx="{x}" cy="{hy}" r="9" fill="{SKIN}"/>'
            f'<path d="M{x-8} {hy+2} Q{x} {hy+16} {x+8} {hy+2} Q{x} {hy+7} {x-8} {hy+2} Z" fill="{beard}" stroke-width="1.5"/>'
            f'<path d="M{x-9} {hy-5} L{x-9} {hy-16} L{x-4.5} {hy-10} L{x} {hy-18} L{x+4.5} {hy-10} L{x+9} {hy-16} L{x+9} {hy-5} Z" fill="{GOLD}" stroke-width="1.8"/>'
            f'<circle cx="{x-3}" cy="{hy-1}" r="1.4" fill="{INK}" stroke="none"/><circle cx="{x+3}" cy="{hy-1}" r="1.4" fill="{INK}" stroke="none"/>'
            f'<rect x="{x-7}" y="{hy+26}" width="14" height="11" rx="1.5" fill="{gift}" stroke-width="1.8"/>'
            f'<path d="M{x-7} {hy+30} L{x+7} {hy+30}" stroke="{GOLD}" stroke-width="2"/>')


I["Wise Men"] = f'''
{_king(22, 50, G, DBR, GOLD)}{_king(78, 50, R, "#5A5A5A", "#C98A4B")}{_king(50, 40, PURPLE, W, "#E3D2B8")}
<polygon points="{star_pts(50,10,7,3)}" fill="{GOLD}" stroke-width="1.6"/>
'''

_crook = "M76 94 L76 24 Q76 10 64 10 Q54 10 54 20"
I["Shepherd"] = f'''
<path d="{_crook}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>
<path d="{_crook}" fill="none" stroke="{LBR}" stroke-width="4.5" stroke-linecap="round"/>
<path d="M34 94 L38 52 Q50 42 62 52 L66 94 Z" fill="#C9A878"/>
<path d="M44 52 L42 94 M56 52 L58 94" stroke="#A9845A" stroke-width="3"/>
<path d="M62 60 L76 50" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M62 60 L76 50" stroke="#C9A878" stroke-width="3.5" stroke-linecap="round"/>
<circle cx="50" cy="36" r="10" fill="{SKIN}"/>
<path d="M43 40 Q50 50 57 40 Q50 44 43 40 Z" fill="{BR}" stroke-width="1.5"/>
<path d="M37 40 Q36 22 50 22 Q64 22 63 40 L66 56 L60 46 Q60 32 50 32 Q40 32 40 46 L34 56 Z" fill="#EDE6D6"/>
<path d="M39 30 Q50 25 61 30" fill="none" stroke="{BR}" stroke-width="3"/>
<circle cx="46" cy="36" r="1.6" fill="{INK}" stroke="none"/><circle cx="54" cy="36" r="1.6" fill="{INK}" stroke="none"/>
<path d="M14 90 L14 96 M28 90 L28 96" stroke-width="2.5"/>
<path d="M10 84 Q6 76 12 72 Q14 66 20 68 Q26 64 30 70 Q36 72 34 80 Q36 88 28 90 L14 90 Q6 90 10 84 Z" fill="{W}"/>
<ellipse cx="9" cy="74" rx="5" ry="4" fill="#6E6E78"/>
<circle cx="8" cy="73" r="1" fill="{W}" stroke="none"/>
'''


# ---------- Extra icons (so a theme can reach 12 per letter = 60 icons) ----------
I["Lamb"] = f'''
<path d="M32 72 L32 90 M44 74 L44 90 M58 74 L58 90 M68 72 L68 90" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<path d="M24 60 Q14 50 24 43 Q26 31 40 35 Q48 25 59 33 Q71 29 75 41 Q85 47 79 60 Q83 72 69 74 Q59 82 47 76 Q35 82 27 74 Q17 70 24 60 Z" fill="{W}"/>
<path d="M36 50 q4 -4 8 0 M52 46 q4 -4 8 0 M42 62 q4 -4 8 0" fill="none" stroke="#C9CED6" stroke-width="2"/>
<ellipse cx="72" cy="38" rx="9" ry="4.5" transform="rotate(-30 72 38)" fill="#F3E3D3"/>
<ellipse cx="80" cy="46" rx="11" ry="10" fill="#F3E3D3"/>
<path d="M72 38 Q76 30 82 34 Q88 30 90 38 Q84 36 80 40 Q76 36 72 38 Z" fill="{W}" stroke-width="1.8"/>
<circle cx="82" cy="45" r="2" fill="{INK}" stroke="none"/><path d="M86 52 Q88 54 90 52" fill="none" stroke-width="1.8"/>
<path d="M70 54 Q78 60 88 56" fill="none" stroke="{R}" stroke-width="4"/><circle cx="78" cy="62" r="4" fill="{GOLD}" stroke-width="1.6"/>
'''

I["Donkey"] = f'''
<path d="M34 66 L32 90 M44 68 L44 90 M62 68 L62 90 M70 66 L72 90" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M34 66 L32 90 M44 68 L44 90 M62 68 L62 90 M70 66 L72 90" stroke="#9A9AA6" stroke-width="3.5" stroke-linecap="round"/>
<path d="M24 52 Q12 58 16 72" fill="none" stroke="{INK}" stroke-width="3"/><path d="M14 70 l2 6 l4 -5 Z" fill="{INK}"/>
<ellipse cx="48" cy="56" rx="27" ry="15" fill="#9A9AA6"/>
<ellipse cx="73" cy="16" rx="3.8" ry="12" transform="rotate(-14 73 16)" fill="#9A9AA6"/>
<ellipse cx="82" cy="17" rx="3.8" ry="12" transform="rotate(14 82 17)" fill="#9A9AA6"/>
<path d="M64 52 L70 32 Q72 24 80 25 L92 38 Q96 46 88 48 L80 46 L78 58 Z" fill="#9A9AA6"/>
<ellipse cx="89" cy="44" rx="6" ry="4.5" fill="#D8D8DE"/><circle cx="90" cy="44" r="1" fill="{INK}" stroke="none"/>
<path d="M70 30 Q64 40 64 52 L68 52 Q68 42 74 33 Z" fill="#4A4A55" stroke-width="1.5"/>
<circle cx="80" cy="33" r="2.2" fill="{INK}" stroke="none"/>
<path d="M38 42 L60 42 L58 62 L40 62 Z" fill="{R}"/><path d="M38 58 L59 58" stroke="{GOLD}" stroke-width="3"/>
'''

I["Love"] = f'''
<path d="M50 90 C50 90 10 66 12 38 C14 20 34 14 50 31 C66 14 86 20 88 38 C90 66 50 90 50 90 Z" fill="{R}"/>
<path d="M24 36 Q26 26 36 26" fill="none" stroke="{W}" stroke-width="4" stroke-linecap="round"/>
<path d="M82 10 C82 10 74 5 75 0 C76 -3 80 -2 82 1 C84 -2 88 -3 89 0 C90 5 82 10 82 10 Z" transform="translate(-2 8)" fill="#F4A3B4" stroke-width="1.6"/>
<path d="M14 66 L14 76 M9 71 L19 71 M86 64 L86 72 M82 68 L90 68" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
'''

I["Church"] = f'''
<ellipse cx="50" cy="92" rx="42" ry="6" fill="{W}"/>
<rect x="24" y="50" width="52" height="40" fill="#F4EFE6"/>
<path d="M18 52 L50 32 L82 52 Z" fill="{R}"/>
<path d="M24 48 L50 32 L76 48 L72 50 L50 37 L28 50 Z" fill="{W}" stroke-width="1.5"/>
<rect x="42" y="20" width="16" height="22" fill="#F4EFE6"/>
<path d="M39 22 L50 11 L61 22 Z" fill="{R}"/>
<path d="M50 1 L50 11 M45.5 5 L54.5 5" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
<circle cx="50" cy="31" r="4" fill="{GOLD}"/>
<path d="M43 90 L43 74 Q50 64 57 74 L57 90 Z" fill="{DR}"/>
<path d="M29 74 L29 64 Q33 58 37 64 L37 74 Z M63 74 L63 64 Q67 58 71 64 L71 74 Z" fill="{GOLD}"/>
'''

_cand = lambda x, y, h, c: (f'<rect x="{x-4.5}" y="{y-h}" width="9" height="{h}" fill="{c}"/>'
                            f'<path d="M{x} {y-h-14} Q{x+6} {y-h-6} {x+3} {y-h-2} Q{x} {y-h} {x-3} {y-h-2} Q{x-6} {y-h-6} {x} {y-h-14} Z" fill="{GOLD}" stroke-width="1.6"/>')
I["Advent Wreath"] = f'''
<path d="M50 62 A42 16 0 1 0 50.01 62 Z M50 70 A24 7 0 1 1 49.99 70 Z" fill="{DG}" fill-rule="evenodd"/>
{_cand(34,72,30,PURPLE)}{_cand(66,72,30,PURPLE)}
{_cand(24,82,24,PURPLE)}{_cand(76,82,24,"#E78FB3")}
<path d="M10 80 A42 16 0 0 0 90 80" fill="none" stroke="{G}" stroke-width="6"/>
{berries(18,84,3)}{berries(50,94,3)}{berries(82,84,3)}
'''

I["Santa Hat"] = f'''
<path d="M18 72 Q22 30 54 16 Q76 10 84 30 Q72 26 66 40 L80 72 Z" fill="{R}"/>
<path d="M54 22 Q42 40 40 70" fill="none" stroke="{DR}" stroke-width="2.5"/>
<rect x="12" y="66" width="76" height="20" rx="10" fill="{W}"/>
<circle cx="84" cy="32" r="9" fill="{W}"/>
<path d="M22 76 l0 0 M34 74 l0 0 M48 78 l0 0 M62 74 l0 0 M76 78 l0 0" stroke="#D5DAE0" stroke-width="5" stroke-linecap="round"/>
'''

I["Owl"] = f'''
<path d="M10 90 Q50 82 92 88" fill="none" stroke="{DBR}" stroke-width="6" stroke-linecap="round"/>
<path d="M28 30 L22 10 L40 22 Z M72 30 L78 10 L60 22 Z" fill="{BR}"/>
<ellipse cx="50" cy="54" rx="28" ry="32" fill="{BR}"/>
<ellipse cx="50" cy="64" rx="17" ry="20" fill="{LBR}"/>
<path d="M42 58 l4 4 l4 -4 l4 4 l4 -4 M42 68 l4 4 l4 -4 l4 4 l4 -4" fill="none" stroke="{BR}" stroke-width="1.8"/>
<path d="M22 50 Q12 66 24 80 Q28 64 28 50 Z M78 50 Q88 66 76 80 Q72 64 72 50 Z" fill="{DBR}"/>
<circle cx="39" cy="38" r="10" fill="{W}"/><circle cx="61" cy="38" r="10" fill="{W}"/>
<circle cx="40" cy="39" r="4.5" fill="{INK}" stroke="none"/><circle cx="60" cy="39" r="4.5" fill="{INK}" stroke="none"/>
<path d="M46 46 L54 46 L50 54 Z" fill="{ORANGE}" stroke-width="1.6"/>
<path d="M40 86 l0 -6 M46 86 l0 -6 M54 86 l0 -6 M60 86 l0 -6" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round"/>
'''

_scales = "".join(
    f'<path d="M{x-6:.1f} {y} Q{x:.1f} {y+11} {x+6:.1f} {y} Z" fill="{LBR}" stroke-width="1.6"/>'
    for y, xs in [(34, (44, 56)), (46, (38, 50, 62)), (58, (36, 48, 60, 72)), (70, (40, 52, 64)), (80, (46, 56))] for x in xs)
I["Pinecone"] = f'''
<path d="M50 20 Q76 32 72 62 Q66 90 50 94 Q34 90 28 62 Q24 32 50 20 Z" fill="{BR}"/>
{_scales}
<path d="M40 30 Q50 26 60 30" fill="none" stroke="{W}" stroke-width="4" stroke-linecap="round"/>
{holly_leaf(50,18,-160,0.6)}{holly_leaf(50,18,-20,0.6)}{berries(50,20,3.4)}
'''

_sr = "M10 74 L78 74 Q92 74 92 62 Q92 54 84 56"
I["Sled"] = f'''
<path d="{_sr}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
<path d="{_sr}" fill="none" stroke="{R}" stroke-width="5" stroke-linecap="round"/>
<path d="M24 62 L24 74 M44 62 L44 74 M64 62 L64 74" stroke-width="4"/>
<rect x="12" y="50" width="66" height="13" rx="3" fill="{LBR}"/>
<path d="M28 50 L28 63 M44 50 L44 63 M60 50 L60 63" stroke="{BR}" stroke-width="2"/>
<path d="M78 56 Q90 40 74 36 Q60 34 64 46" fill="none" stroke="{GOLD}" stroke-width="3"/>
<path d="M8 92 Q50 84 94 92" fill="none" stroke="#C9D8E4" stroke-width="3" stroke-linecap="round"/>
'''

I["Bow"] = f'''
<path d="M46 52 L30 92 L40 88 L46 96 L52 56 Z" fill="{R}"/><path d="M54 52 L70 92 L60 88 L54 96 L48 56 Z" fill="{R}"/>
<path d="M50 50 Q20 14 10 34 Q4 56 50 50 Z" fill="{R}"/><path d="M50 50 Q80 14 90 34 Q96 56 50 50 Z" fill="{R}"/>
<path d="M44 46 Q24 28 18 38 M56 46 Q76 28 82 38" fill="none" stroke="{DR}" stroke-width="2"/>
<ellipse cx="50" cy="50" rx="9" ry="8" fill="{DR}"/>
'''

ICONS = I
