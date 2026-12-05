"""Baby Shower theme - header scenes.

Each scene returns SVG markup on a 500x188 canvas (the engine wraps it). Pale nursery colors,
with the middle third (x 170-330) kept clear for the title. "clouds" and "meadow" suit every
preset; "seaside" (boy), "blossoms" (girl) and "balloons" (surprise) belong to one each.
"""
import math
import random

VB_W, VB_H = 500, 188
LINE = "#CFC6CC"
BLUE, LBLUE, PINK, LPINK = "#CFE0F0", "#E6F0F8", "#F6D3D8", "#FBE6E9"
SAGE, LSAGE, BUTTER, CREAM, PEACH = "#D3E4CD", "#E7F0E3", "#F8E8B0", "#FFF9EE", "#FADCC8"


def sky(c1="#EEF5FB", c2="#FFFFFF"):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{VB_W}" height="{VB_H}" fill="url(#sky)"/>')


def hills(y=160, fill=LSAGE, fill2=SAGE):
    return (f'<path d="M0 {y - 8} Q120 {y - 34} 250 {y - 10} Q380 {y - 36} 500 {y - 6} L500 188 L0 188 Z" fill="{fill}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M0 {y + 6} Q160 {y - 12} 300 {y + 6} Q420 {y - 6} 500 {y + 8} L500 188 L0 188 Z" fill="{fill2}" stroke="{LINE}" stroke-width="1.2"/>')


def cloud(x, y, s=1.0, fill="#FFFFFF"):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M-30 10 Q-34 -4 -20 -6 Q-16 -20 0 -16 Q10 -26 22 -14 '
            f'Q36 -14 32 0 Q40 10 28 12 L-24 12 Q-34 12 -30 10 Z" fill="{fill}" stroke="{LINE}" stroke-width="{1.2 / s:.2f}"/>')


def star(x, y, r, fill=BUTTER):
    pts = " ".join(f"{x + (r if i % 2 == 0 else r * 0.45) * math.sin(math.pi * i / 5):.1f},"
                   f"{y - (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi * i / 5):.1f}" for i in range(10))
    return f'<polygon points="{pts}" fill="{fill}" stroke="{LINE}" stroke-width="1.1" stroke-linejoin="round"/>'


def heart(x, y, s, fill=PINK):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0 9 C-12 0 -12 -10 -5 -10 C-2 -10 0 -7 0 -5 '
            f'C0 -7 2 -10 5 -10 C12 -10 12 0 0 9 Z" fill="{fill}" stroke="{LINE}" stroke-width="{1.2 / s:.2f}"/>')


def scene_clouds():
    return (sky("#EEF5FB") + hills(170) + cloud(70, 60, 1.2) + cloud(150, 110, 0.8) + cloud(420, 54, 1.1) + cloud(360, 112, 0.8)
            + f'<path d="M470 22 a16 16 0 1 0 14 24 a12 12 0 1 1 -14 -24 Z" fill="{BUTTER}" stroke="{LINE}" stroke-width="1.2"/>'
            + star(26, 26, 7) + star(118, 30, 5) + star(330, 28, 5) + star(440, 100, 6))


def sheep(x, y, s=1.0):
    fluff = "".join(f'<circle cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" r="{7 * s:.1f}" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.1"/>'
                    for dx, dy in ((-10, 0), (-3, -6), (5, -6), (11, 0), (4, 5), (-4, 5)))
    return (f'<rect x="{x - 8 * s:.0f}" y="{y + 6 * s:.0f}" width="{3 * s:.1f}" height="{8 * s:.1f}" fill="#BDB3B8"/>'
            f'<rect x="{x + 5 * s:.0f}" y="{y + 6 * s:.0f}" width="{3 * s:.1f}" height="{8 * s:.1f}" fill="#BDB3B8"/>'
            + fluff + f'<ellipse cx="{x + 17 * s:.0f}" cy="{y - 3 * s:.0f}" rx="{5 * s:.1f}" ry="{6 * s:.1f}" fill="{CREAM}" stroke="{LINE}" stroke-width="1.1"/>')


def daisy(x, y, r=6):
    pet = "".join(f'<ellipse cx="{x}" cy="{y - r}" rx="{r * 0.35:.1f}" ry="{r * 0.7:.1f}" transform="rotate({a} {x} {y})" '
                  f'fill="#FFFFFF" stroke="{LINE}" stroke-width="1"/>' for a in range(0, 360, 45))
    return pet + f'<circle cx="{x}" cy="{y}" r="{r * 0.4:.1f}" fill="{BUTTER}" stroke="{LINE}" stroke-width="1"/>'


def scene_meadow():
    r = random.Random(5)
    flowers = "".join(daisy(r.choice([r.uniform(10, 150), r.uniform(350, 490)]), r.uniform(160, 180), 5) for _ in range(10))
    return (sky("#F4F8EE") + hills(166) + sheep(60, 140, 1.3) + sheep(130, 150, 1.0) + sheep(420, 142, 1.2)
            + cloud(90, 44, 0.9) + cloud(410, 50, 1.0) + flowers
            + f'<circle cx="470" cy="34" r="16" fill="{BUTTER}" stroke="{LINE}" stroke-width="1.2"/>')


def boat(x, y, s=1.0, sail=LBLUE):
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<path d="M0 -40 L0 0" stroke="{LINE}" stroke-width="2"/>'
            f'<path d="M2 -38 L24 -4 L2 -4 Z" fill="{sail}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M-2 -30 L-18 -4 L-2 -4 Z" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M-26 0 L28 0 L20 12 L-18 12 Z" fill="{BLUE}" stroke="{LINE}" stroke-width="1.2"/></g>')


def scene_seaside():
    waves = "".join(f'<path d="M{x} {y} q10 -6 20 0 t20 0 t20 0" fill="none" stroke="{BLUE}" stroke-width="2"/>'
                    for x, y in ((20, 176), (110, 168), (360, 170), (430, 178)))
    return (sky("#EAF3FA") + f'<rect x="0" y="150" width="500" height="38" fill="{LBLUE}" stroke="{LINE}" stroke-width="1.2"/>'
            + boat(80, 150, 1.4) + boat(150, 154, 0.9, BUTTER) + boat(420, 150, 1.3, SAGE) + waves
            + cloud(60, 40, 0.9) + cloud(440, 44, 1.0)
            + f'<path d="M140 50 q6 -6 12 0 q6 -6 12 0 M372 70 q5 -5 10 0 q5 -5 10 0" fill="none" stroke="{LINE}" stroke-width="1.6"/>')


def butterfly(x, y, s, fill=PINK):
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<path d="M0 0 Q-14 -18 -20 -8 Q-22 4 0 2 Q-16 10 -10 18 Q-2 20 0 2 Z" fill="{fill}" stroke="{LINE}" stroke-width="1"/>'
            f'<path d="M0 0 Q14 -18 20 -8 Q22 4 0 2 Q16 10 10 18 Q2 20 0 2 Z" fill="{fill}" stroke="{LINE}" stroke-width="1"/></g>')


def blossom(x, y, r, fill=LPINK):
    pet = "".join(f'<circle cx="{x + r * 0.7 * math.cos(math.radians(a)):.1f}" cy="{y + r * 0.7 * math.sin(math.radians(a)):.1f}" '
                  f'r="{r * 0.55:.1f}" fill="{fill}" stroke="{LINE}" stroke-width="1"/>' for a in range(0, 360, 72))
    return pet + f'<circle cx="{x}" cy="{y}" r="{r * 0.35:.1f}" fill="{BUTTER}" stroke="{LINE}" stroke-width="1"/>'


def scene_blossoms():
    r = random.Random(9)
    bl = "".join(blossom(r.choice([r.uniform(10, 150), r.uniform(350, 490)]), r.uniform(140, 175), r.uniform(7, 10),
                         r.choice([PINK, LPINK, PEACH, "#FFFFFF"])) for _ in range(16))
    return (sky("#FDF1F3") + hills(170, LSAGE, SAGE) + bl + butterfly(60, 60, 1.2) + butterfly(140, 96, 0.8, PEACH)
            + butterfly(430, 56, 1.1, LPINK) + butterfly(360, 104, 0.8) + heart(470, 100, 0.6) + heart(30, 110, 0.5, PEACH))


def balloon(x, y, s, a, b):
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<path d="M-6 26 L-4 34 M6 26 L4 34" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M0 -24 C-20 -24 -24 -6 -18 6 C-14 16 -6 20 -6 26 L6 26 C6 20 14 16 18 6 C24 -6 20 -24 0 -24 Z" fill="{a}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M0 -24 C-8 -14 -8 12 -3 26 L3 26 C8 12 8 -14 0 -24 Z" fill="{b}" stroke="{LINE}" stroke-width="1"/>'
            f'<rect x="-5" y="34" width="10" height="8" rx="1" fill="#E8D5C4" stroke="{LINE}" stroke-width="1"/></g>')


def scene_balloons():
    return (sky("#FBF6E8") + hills(172) + balloon(36, 96, 1.1, BUTTER, CREAM) + balloon(110, 120, 0.7, SAGE, CREAM)
            + balloon(466, 92, 1.05, SAGE, BUTTER) + balloon(394, 122, 0.7, PEACH, CREAM)
            + cloud(110, 34, 0.7) + cloud(400, 128, 0.7) + star(480, 120, 6) + star(24, 130, 5))


SCENES = {"clouds": scene_clouds, "meadow": scene_meadow, "seaside": scene_seaside,
          "blossoms": scene_blossoms, "balloons": scene_balloons}
