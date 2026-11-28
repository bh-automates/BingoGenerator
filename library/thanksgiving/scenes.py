"""Thanksgiving theme - header scenes.

Each scene returns SVG markup on a 500x188 canvas (the engine wraps it). Pale
autumn colors, and the middle third (x 170-330) kept fairly clear for the title.
"""
import math
import random

VB_W, VB_H = 500, 188
LINE = "#D9BFA0"                      # soft tan outline
HILL1, HILL2, HILL3 = "#F7E8D0", "#FBF1E2", "#FDF7EE"
LEAF = ["#F7CFA8", "#F5DDA6", "#F2BFB0", "#F9E2C0"]
TRUNK = "#E2CDB8"


def sky(c1="#FCEFDF", c2="#FFFFFF"):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{VB_W}" height="{VB_H}" fill="url(#sky)"/>')


def sun(x=452, y=36, r=16):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFF0CF" stroke="#EED6A6" stroke-width="1.4"/>'


def leaf(x, y, s, ang, fill):
    d = ("M0 8 L-1 3 L-7 5 L-5 1 L-10 -3 L-6 -4 L-8 -9 L-3 -8 L-2 -11 L0 -7 L2 -11 L3 -8 L8 -9 L6 -4 L10 -3 L5 1 L7 5 L1 3 Z")
    return (f'<path d="{d}" transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s})" fill="{fill}" '
            f'stroke="{LINE}" stroke-width="{1.1 / s:.2f}" stroke-linejoin="round"/>')


def falling(seed, n=16, xs=((8, 160), (340, 492)), ys=(10, 120)):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        lo, hi = r.choice(xs)
        out.append(leaf(r.uniform(lo, hi), r.uniform(*ys), r.uniform(0.7, 1.1), r.uniform(0, 360), r.choice(LEAF)))
    return "".join(out)


def tree(x, base, h, fill, line=LINE):
    """Round-crowned fall tree."""
    r = h * 0.32
    cy = base - h + r
    return (f'<path d="M{x - 3} {base} L{x - 2} {cy + r * 0.4:.0f} L{x + 2} {cy + r * 0.4:.0f} L{x + 3} {base} Z" fill="{TRUNK}" stroke="{line}" stroke-width="1.3"/>'
            f'<path d="M{x - r:.0f} {cy + r * 0.3:.0f} Q{x - r * 1.15:.0f} {cy - r * 0.6:.0f} {x - r * 0.3:.0f} {cy - r * 0.85:.0f} '
            f'Q{x:.0f} {cy - r * 1.25:.0f} {x + r * 0.4:.0f} {cy - r * 0.85:.0f} Q{x + r * 1.2:.0f} {cy - r * 0.6:.0f} {x + r:.0f} {cy + r * 0.3:.0f} '
            f'Q{x + r * 0.6:.0f} {cy + r * 0.85:.0f} {x:.0f} {cy + r * 0.7:.0f} Q{x - r * 0.6:.0f} {cy + r * 0.85:.0f} {x - r:.0f} {cy + r * 0.3:.0f} Z" '
            f'fill="{fill}" stroke="{line}" stroke-width="1.3" stroke-linejoin="round"/>')


def pumpkin(x, base, r):
    return (f'<ellipse cx="{x - r * 0.45:.1f}" cy="{base - r * 0.8:.1f}" rx="{r * 0.6:.1f}" ry="{r * 0.8:.1f}" fill="#F8D2AC" stroke="{LINE}" stroke-width="1.2"/>'
            f'<ellipse cx="{x + r * 0.45:.1f}" cy="{base - r * 0.8:.1f}" rx="{r * 0.6:.1f}" ry="{r * 0.8:.1f}" fill="#F8D2AC" stroke="{LINE}" stroke-width="1.2"/>'
            f'<ellipse cx="{x}" cy="{base - r * 0.8:.1f}" rx="{r * 0.5:.1f}" ry="{r * 0.82:.1f}" fill="#F9DABA" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M{x} {base - r * 1.55:.1f} l1 -{r * 0.45:.1f}" stroke="#C9B89A" stroke-width="2.2" stroke-linecap="round"/>')


def bale(x, base, w):
    h = w * 0.55
    return (f'<rect x="{x}" y="{base - h:.1f}" width="{w}" height="{h:.1f}" rx="2" fill="#F8E7B8" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M{x + w * 0.3:.1f} {base - h:.1f} l0 {h:.1f} M{x + w * 0.7:.1f} {base - h:.1f} l0 {h:.1f}" stroke="#EBC6B8" stroke-width="1.6"/>')


def scene_harvest():
    s = [sky(), sun(), falling(1)]
    s.append(f'<path d="M0 128 Q120 108 240 124 Q360 106 500 122 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.4"/>')
    s.append(tree(30, 132, 72, LEAF[0]) + tree(70, 128, 56, LEAF[1]) + tree(470, 128, 70, LEAF[2]) + tree(432, 130, 52, LEAF[1]))
    s.append(f'<path d="M0 150 Q130 138 250 148 Q380 158 500 144 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.4"/>')
    s.append(bale(96, 160, 34) + pumpkin(60, 166, 12) + pumpkin(140, 168, 9) + pumpkin(372, 168, 11) + bale(400, 162, 36) + pumpkin(456, 168, 13))
    s.append(f'<path d="M0 172 Q130 166 250 174 Q380 180 500 170 L500 188 L0 188 Z" fill="{HILL3}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


def scene_orchard():
    s = [sky("#FDF2E2"), falling(2, 20)]
    s.append(f'<path d="M0 132 Q120 120 250 130 Q380 118 500 130 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.4"/>')
    for x, b, h, c in [(20, 140, 80, 2), (64, 136, 92, 0), (110, 140, 70, 1), (150, 146, 52, 3),
                       (350, 146, 52, 3), (392, 140, 72, 1), (438, 136, 92, 0), (482, 140, 80, 2)]:
        s.append(tree(x, b, h, LEAF[c]))
    r = random.Random(7)
    for lo, hi in ((10, 150), (350, 490)):
        for _ in range(9):
            s.append(f'<circle cx="{r.uniform(lo, hi):.0f}" cy="{r.uniform(80, 120):.0f}" r="2.6" fill="#F2B3A8" stroke="{LINE}" stroke-width="0.8"/>')
    s.append(f'<path d="M0 160 Q130 150 250 158 Q380 166 500 154 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.4"/>')
    s.append(f'<path d="M110 170 l30 0 l-4 12 l-22 0 Z" fill="#EFD8BE" stroke="{LINE}" stroke-width="1.2"/>'
             '<circle cx="118" cy="168" r="4" fill="#F2B3A8" stroke="#D9BFA0" stroke-width="1"/><circle cx="127" cy="166" r="4" fill="#F5DDA6" stroke="#D9BFA0" stroke-width="1"/><circle cx="135" cy="168" r="4" fill="#F2B3A8" stroke="#D9BFA0" stroke-width="1"/>')
    s.append(f'<path d="M0 176 Q130 170 250 178 Q380 184 500 174 L500 188 L0 188 Z" fill="{HILL3}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


def scene_farm():
    s = [sky(), sun(48, 34, 15), falling(3, 12)]
    s.append(f'<path d="M0 134 Q120 112 250 128 Q380 110 500 126 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.4"/>')
    # barn + silo on the right
    bx, bb = 392, 146
    s.append(f'<rect x="{bx + 64}" y="{bb - 72}" width="20" height="72" fill="#EDE3D8" stroke="{LINE}" stroke-width="1.3"/>'
             f'<path d="M{bx + 64} {bb - 72} Q{bx + 74} {bb - 88} {bx + 84} {bb - 72} Z" fill="#E8DCCF" stroke="{LINE}" stroke-width="1.3"/>')
    s.append(f'<path d="M{bx - 4} {bb - 40} L{bx + 8} {bb - 58} L{bx + 30} {bb - 68} L{bx + 52} {bb - 58} L{bx + 64} {bb - 40} Z" fill="#EFC3BC" stroke="{LINE}" stroke-width="1.3" stroke-linejoin="round"/>'
             f'<rect x="{bx}" y="{bb - 41}" width="60" height="41" fill="#F5D3CC" stroke="{LINE}" stroke-width="1.3"/>'
             f'<rect x="{bx + 20}" y="{bb - 26}" width="20" height="26" fill="#F5D3CC" stroke="#FFFFFF" stroke-width="2"/>'
             f'<path d="M{bx + 20} {bb - 26} L{bx + 40} {bb} M{bx + 40} {bb - 26} L{bx + 20} {bb}" stroke="#FFFFFF" stroke-width="2"/>')
    s.append(tree(366, 140, 54, LEAF[1]))
    # fence + corn rows on the left
    for x in range(12, 160, 14):
        s.append(f'<path d="M{x} 150 L{x} 132" stroke="#E2CDB8" stroke-width="3" stroke-linecap="round"/>')
    s.append('<path d="M8 138 L162 138 M8 146 L162 146" stroke="#E2CDB8" stroke-width="2.4" stroke-linecap="round"/>')
    for x in (30, 60, 90, 120):
        s.append(f'<path d="M{x} 132 L{x} 100" stroke="#DCCB9C" stroke-width="2"/>'
                 f'<path d="M{x} 118 q-10 -2 -14 -10 M{x} 112 q10 -2 14 -10 M{x} 104 q-8 -4 -10 -10" fill="none" stroke="#DCCB9C" stroke-width="2" stroke-linecap="round"/>'
                 f'<ellipse cx="{x + 3}" cy="{116}" rx="2.5" ry="6" fill="#F8E7B8" stroke="{LINE}" stroke-width="1"/>')
    s.append(f'<path d="M0 158 Q130 148 250 156 Q380 164 500 152 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.4"/>')
    s.append(pumpkin(44, 172, 10) + pumpkin(140, 174, 8) + pumpkin(440, 172, 11))
    s.append(f'<path d="M0 176 Q130 170 250 178 Q380 184 500 174 L500 188 L0 188 Z" fill="{HILL3}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


def _goose(x, y, s=1.0):
    return (f'<path d="M{x - 9 * s:.1f} {y + 2 * s:.1f} Q{x - 4 * s:.1f} {y - 5 * s:.1f} {x:.1f} {y:.1f} '
            f'Q{x + 4 * s:.1f} {y - 5 * s:.1f} {x + 9 * s:.1f} {y + 2 * s:.1f}" fill="none" stroke="#C9B6A2" stroke-width="2" stroke-linecap="round"/>')


def scene_geese():
    s = [sky("#FCEBD8"), sun(250, 150, 30)]
    for x, y, sz in [(70, 30, 1.2), (56, 42, 1.0), (84, 42, 1.0), (42, 54, 0.9), (98, 54, 0.9), (28, 66, 0.8), (112, 66, 0.8),
                     (410, 44, 1.0), (398, 54, 0.85), (422, 54, 0.85), (386, 64, 0.75)]:
        s.append(_goose(x, y, sz))
    s.append(falling(4, 10, ys=(60, 130)))
    s.append(f'<path d="M0 132 Q100 112 200 130 Q300 146 380 124 Q450 110 500 122 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.4"/>')
    s.append(tree(24, 138, 66, LEAF[2]) + tree(62, 136, 50, LEAF[0]) + tree(452, 132, 64, LEAF[1]) + tree(488, 134, 52, LEAF[0]))
    s.append(f'<path d="M0 158 Q130 146 250 156 Q380 166 500 150 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.4"/>')
    # wheat tufts
    for x in (100, 120, 380, 400, 418):
        s.append(f'<path d="M{x} 166 l-3 -18 M{x} 166 l0 -20 M{x} 166 l3 -18" fill="none" stroke="#E4CF96" stroke-width="1.8" stroke-linecap="round"/>'
                 f'<ellipse cx="{x}" cy="144" rx="2.5" ry="5" fill="#F5E2AE" stroke="{LINE}" stroke-width="0.9"/>')
    s.append(f'<path d="M0 176 Q130 170 250 178 Q380 184 500 174 L500 188 L0 188 Z" fill="{HILL3}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


SCENES = {"harvest": scene_harvest, "orchard": scene_orchard, "farm": scene_farm, "geese": scene_geese}
