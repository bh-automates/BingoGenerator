"""Bridal Shower theme - header scenes.

Each scene returns SVG markup on a 500x188 canvas (the engine wraps it). Pale garden colors,
with the middle third (x 170-330) kept clear for the title.
"""
import math
import random

VB_W, VB_H = 500, 188
LINE = "#D8C3C8"                       # soft rose-gray outline
ROSE, BLUSH, PEACH = "#F4C9D0", "#FBE3E7", "#FBDCC8"
SAGE, LSAGE = "#CFE0CA", "#E4EFE1"
GOLD, CREAM, SKY = "#F6E3B0", "#FFF9F0", "#EEF3F8"


def sky(c1="#FDF1F3", c2="#FFFFFF"):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{VB_W}" height="{VB_H}" fill="url(#sky)"/>')


def ground(y=164, fill=LSAGE):
    return f'<path d="M0 {y} Q250 {y - 14} 500 {y} L500 188 L0 188 Z" fill="{fill}" stroke="{LINE}" stroke-width="1.3"/>'


def leaf(x, y, ln, ang, fill=SAGE):
    w = ln * 0.4
    return (f'<path transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f})" d="M0 0 Q{w:.1f} {-ln / 2:.1f} 0 {-ln:.1f} '
            f'Q{-w:.1f} {-ln / 2:.1f} 0 0 Z" fill="{fill}" stroke="{LINE}" stroke-width="1.1"/>')


def bloom(x, y, r, fill=ROSE):
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M{x - r * 0.4:.1f} {y:.1f} a{r * 0.4:.1f} {r * 0.4:.1f} 0 1 1 {r * 0.4:.1f} {r * 0.4:.1f}" '
            f'fill="none" stroke="{LINE}" stroke-width="1.1"/>')


def daisy(x, y, r=7):
    pet = "".join(f'<ellipse cx="{x}" cy="{y - r}" rx="{r * 0.35:.1f}" ry="{r * 0.7:.1f}" transform="rotate({a} {x} {y})" '
                  f'fill="#FFFFFF" stroke="{LINE}" stroke-width="1"/>' for a in range(0, 360, 45))
    return pet + f'<circle cx="{x}" cy="{y}" r="{r * 0.4:.1f}" fill="{GOLD}" stroke="{LINE}" stroke-width="1"/>'


def heart(x, y, s, fill=ROSE):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0 9 C-12 0 -12 -10 -5 -10 C-2 -10 0 -7 0 -5 '
            f'C0 -7 2 -10 5 -10 C12 -10 12 0 0 9 Z" fill="{fill}" stroke="{LINE}" stroke-width="{1.2 / s:.2f}"/>')


def cluster(x, base, seed, flip=False):
    """A low cluster of roses, daisies and leaves growing up from (x, base)."""
    r = random.Random(seed)
    out = []
    for i in range(9):
        out.append(leaf(x + r.uniform(-40, 40), base, r.uniform(20, 34), r.uniform(-50, 50), r.choice([SAGE, LSAGE])))
    for i in range(5):
        out.append(bloom(x + r.uniform(-34, 34), base - r.uniform(14, 34), r.choice([8, 9, 10]), r.choice([ROSE, BLUSH, PEACH])))
    for i in range(3):
        out.append(daisy(x + r.uniform(-38, 38), base - r.uniform(8, 26), 6))
    return "".join(out)


def scene_garden():
    return (sky() + ground() + cluster(60, 168, 1) + cluster(130, 172, 2) + cluster(370, 172, 3) + cluster(440, 168, 4)
            + heart(40, 40, 0.8, BLUSH) + heart(470, 54, 0.7, ROSE) + heart(130, 70, 0.55, PEACH) + heart(380, 34, 0.6, BLUSH))


def cottage(x, base):
    return (f'<rect x="{x}" y="{base - 62}" width="74" height="62" fill="{CREAM}" stroke="{LINE}" stroke-width="1.4"/>'
            f'<path d="M{x - 8} {base - 58} L{x + 37} {base - 96} L{x + 82} {base - 58} Z" fill="{ROSE}" stroke="{LINE}" stroke-width="1.4"/>'
            f'<rect x="{x + 52}" y="{base - 100}" width="10" height="22" fill="{BLUSH}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<rect x="{x + 29}" y="{base - 34}" width="18" height="34" rx="2" fill="{SAGE}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<rect x="{x + 8}" y="{base - 48}" width="14" height="14" fill="{GOLD}" stroke="{LINE}" stroke-width="1.2"/>'
            f'<rect x="{x + 54}" y="{base - 48}" width="14" height="14" fill="{GOLD}" stroke="{LINE}" stroke-width="1.2"/>'
            + heart(x + 37, base - 70, 0.45, BLUSH))


def tree(x, base, h, fill=SAGE):
    return (f'<rect x="{x - 4}" y="{base - h * 0.45:.0f}" width="8" height="{h * 0.45:.0f}" fill="#E8D5C4" stroke="{LINE}" stroke-width="1.2"/>'
            f'<circle cx="{x}" cy="{base - h * 0.65:.0f}" r="{h * 0.33:.0f}" fill="{fill}" stroke="{LINE}" stroke-width="1.3"/>')


def scene_cottage():
    return (sky("#EEF4F0") + ground(166, LSAGE) + tree(14, 168, 64, LSAGE)
            + f'<g transform="translate(26,166) scale(0.62) translate(0,-166)">{cottage(0, 166)}</g>'
            + f'<path d="M66 186 Q90 178 120 174" fill="none" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>'
            + tree(420, 170, 62) + tree(456, 166, 76, LSAGE) + tree(490, 170, 54)
            + cluster(150, 174, 7) + cluster(350, 176, 8)
            + f'<path d="M400 40 Q408 34 416 40 Q408 42 400 40 Z M420 30 Q426 25 432 30 Q426 32 420 30 Z" fill="none" stroke="{LINE}" stroke-width="1.6"/>')


def bunting(x0, y0, x1, y1, sag, n, seed):
    r = random.Random(seed)
    pts = [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n + sag * math.sin(math.pi * t / n)) for t in range(n + 1)]
    path = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    out = [f'<path d="{path}" fill="none" stroke="{LINE}" stroke-width="1.4"/>']
    cols = [ROSE, SAGE, GOLD, BLUSH, PEACH]
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        out.append(f'<path d="M{ax + 1:.0f} {ay:.0f} L{bx - 1:.0f} {by:.0f} L{mx:.0f} {my + 20:.0f} Z" fill="{cols[i % 5]}" '
                   f'stroke="{LINE}" stroke-width="1.2" stroke-linejoin="round"/>')
    return "".join(out)


def scene_bunting():
    return (sky("#FFF6EC") + ground(170, BLUSH) + bunting(-4, 8, 160, 30, 26, 7, 1) + bunting(340, 30, 504, 8, 26, 7, 2)
            + cluster(70, 176, 11) + cluster(430, 176, 12)
            + heart(150, 92, 0.6, ROSE) + heart(350, 100, 0.6, PEACH))


SCENES = {"garden": scene_garden, "cottage": scene_cottage, "bunting": scene_bunting}
