"""Standard Bingo theme - header scenes.

Each scene returns SVG markup on a 500x188 canvas (the engine wraps it). Pale colors, the
middle third (x 170-330) kept clear for the title. Only the gradient id "sky" is used, which
the engine makes unique per card.

  balls, confetti    classic (plain and ball styles)
  fireworks, finale  fireworks style
  seasons, hills     seasons style
"""
import math
import random

VB_W, VB_H = 500, 188
LINE = "#C9C3D6"                                  # soft outline
PALE = {"B": "#F6B9B9", "I": "#FBD7A6", "N": "#BFE3C3", "G": "#B9D4F1", "O": "#D9C3EC"}
SIDES = ((10, 160), (340, 490))


def sky(c1="#F4F1FB", c2="#FFFFFF"):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{VB_W}" height="{VB_H}" fill="url(#sky)"/>')


def pale_ball(x, y, r, col):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" stroke="{LINE}" stroke-width="1.3"/>'
            f'<circle cx="{x:.1f}" cy="{y + r * 0.05:.1f}" r="{r * 0.55:.1f}" fill="#FFFFFF" stroke="{LINE}" stroke-width="1"/>'
            f'<path d="M{x - r * 0.62:.1f} {y - r * 0.3:.1f} Q{x - r * 0.5:.1f} {y - r * 0.72:.1f} {x - r * 0.05:.1f} {y - r * 0.82:.1f}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{max(1.5, r * 0.12):.1f}" stroke-linecap="round"/>')


def ground(y=170, col="#EEE9F6"):
    return f'<path d="M0 {y} Q125 {y - 8} 250 {y} T500 {y} L500 188 L0 188 Z" fill="{col}" stroke="{LINE}" stroke-width="1.2"/>'


def scene_balls():
    s = sky() + ground()
    cols = list(PALE.values())
    # a heap of balls in each corner, a couple rolling toward the middle
    left = [(30, 152, 18), (66, 154, 16), (48, 124, 16), (98, 158, 12), (82, 132, 11), (20, 118, 11), (130, 162, 9)]
    right = [(470, 152, 18), (434, 154, 16), (452, 124, 16), (402, 158, 12), (418, 132, 11), (480, 118, 11), (370, 162, 9)]
    for i, (x, y, r) in enumerate(left + right):
        s += pale_ball(x, y, r, cols[i % 5])
    for x, y, r in [(70, 40, 7), (130, 70, 5), (430, 46, 7), (372, 74, 5), (24, 70, 4), (476, 80, 4)]:
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{LINE}" stroke-width="1.2" stroke-dasharray="2 3"/>'
    return s


def confetti(seed, n=46, xs=SIDES, ys=(8, 176)):
    r = random.Random(seed)
    out = []
    cols = list(PALE.values()) + ["#FFF0B8"]
    for _ in range(n):
        lo, hi = r.choice(xs)
        x, y, a, col = r.uniform(lo, hi), r.uniform(*ys), r.uniform(0, 180), r.choice(cols)
        if r.random() < 0.55:
            out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="9" height="4.5" rx="1" fill="{col}" stroke="{LINE}" '
                       f'stroke-width="0.9" transform="rotate({a:.0f} {x:.0f} {y:.0f})"/>')
        else:
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(2.5, 4):.1f}" fill="{col}" stroke="{LINE}" stroke-width="0.9"/>')
    return "".join(out)


def streamer(x0, y0, x1, y1, col):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return (f'<path d="M{x0} {y0} Q{mx - 22} {my - 18} {mx} {my} T{x1} {y1}" fill="none" stroke="{LINE}" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M{x0} {y0} Q{mx - 22} {my - 18} {mx} {my} T{x1} {y1}" fill="none" stroke="{col}" stroke-width="3.5" stroke-linecap="round"/>')


def scene_confetti():
    s = sky("#FFF6EC")
    s += streamer(8, 30, 150, 60, PALE["B"]) + streamer(20, 150, 140, 110, PALE["G"])
    s += streamer(492, 34, 352, 64, PALE["N"]) + streamer(480, 152, 360, 112, PALE["O"])
    return s + confetti(75)


def burst(cx, cy, R, col, rays=12):
    out = []
    for k in range(rays):
        a = 2 * math.pi * k / rays
        out.append(f'<path d="M{cx + R * .3 * math.cos(a):.1f} {cy + R * .3 * math.sin(a):.1f} L{cx + R * math.cos(a):.1f} '
                   f'{cy + R * math.sin(a):.1f}" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>')
        out.append(f'<circle cx="{cx + R * 1.14 * math.cos(a):.1f}" cy="{cy + R * 1.14 * math.sin(a):.1f}" r="1.6" fill="{col}"/>')
    return "".join(out)


def skyline(base=188):
    r = random.Random(7)
    out, x = [], 0
    while x < VB_W:
        w = r.randint(16, 34)
        h = r.randint(14, 40) if not 170 < x < 330 else r.randint(8, 18)   # lower in the middle, under the title
        out.append(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h + 2}" fill="#E4DDF2" stroke="{LINE}" stroke-width="1"/>')
        x += w
    return "".join(out)


def scene_fireworks():
    s = sky("#E9E4F7", "#FBF7FF")
    for cx, cy, R, col in [(48, 46, 30, "#F7C6DA"), (126, 86, 22, "#BFE6EC"), (448, 50, 30, "#FBE2A6"),
                           (372, 92, 22, "#D9C3EC"), (92, 128, 16, "#CDEBC0"), (418, 132, 16, "#F6B9B9")]:
        s += burst(cx, cy, R, col)
    for x, y in [(160, 20), (340, 26), (14, 98), (488, 104), (200, 12), (300, 14)]:
        s += f'<circle cx="{x}" cy="{y}" r="1.6" fill="#D2C8EA"/>'
    return s + skyline()


def scene_finale():
    s = sky("#EDE6F8", "#FFFDF6")
    r = random.Random(31)
    cols = ["#F7C6DA", "#BFE6EC", "#FBE2A6", "#D9C3EC", "#CDEBC0", "#F6B9B9"]
    for i in range(9):
        lo, hi = SIDES[i % 2]
        s += burst(r.uniform(lo + 14, hi - 14), r.uniform(26, 150), r.uniform(12, 24), cols[i % 6], rays=10)
    for x0, x1 in [(40, 60), (120, 110), (380, 390), (460, 440)]:          # rising trails
        s += f'<path d="M{x0} 188 Q{(x0 + x1) / 2} 172 {x1} 156" fill="none" stroke="#E2D6F0" stroke-width="2" stroke-dasharray="3 4"/>'
    return s


# --------------------------------------------------------------- seasons
def blossom_tree(x, base, h):
    r = h * 0.34
    cy = base - h + r
    s = (f'<path d="M{x - 3} {base} L{x - 2} {cy + r * 0.4:.0f} L{x + 2} {cy + r * 0.4:.0f} L{x + 3} {base} Z" fill="#E6D6C6" stroke="{LINE}" stroke-width="1.2"/>'
         f'<circle cx="{x}" cy="{cy:.0f}" r="{r:.0f}" fill="#F9D3E1" stroke="{LINE}" stroke-width="1.2"/>')
    rr = random.Random(x)
    for _ in range(9):
        a, d = rr.uniform(0, 2 * math.pi), rr.uniform(0, r * 0.75)
        s += f'<circle cx="{x + d * math.cos(a):.1f}" cy="{cy + d * math.sin(a):.1f}" r="2.2" fill="#FFFFFF" stroke="#F0B6CB" stroke-width="0.8"/>'
    return s


def fall_tree(x, base, h):
    r = h * 0.34
    cy = base - h + r
    return (f'<path d="M{x - 3} {base} L{x - 2} {cy + r * 0.4:.0f} L{x + 2} {cy + r * 0.4:.0f} L{x + 3} {base} Z" fill="#E6D6C6" stroke="{LINE}" stroke-width="1.2"/>'
            f'<circle cx="{x}" cy="{cy:.0f}" r="{r:.0f}" fill="#F8CFA6" stroke="{LINE}" stroke-width="1.2"/>'
            f'<circle cx="{x - r * 0.4:.0f}" cy="{cy + r * 0.1:.0f}" r="{r * 0.45:.0f}" fill="#F6BE97" stroke="none"/>')


def snowy_pine(x, base, h):
    w = h * 0.36
    return (f'<rect x="{x - 2.5}" y="{base - 8}" width="5" height="8" fill="#E6D6C6" stroke="{LINE}" stroke-width="1"/>'
            f'<path d="M{x} {base - h} L{x + w} {base - 7} L{x - w} {base - 7} Z" fill="#CFE6D4" stroke="{LINE}" stroke-width="1.2"/>'
            f'<path d="M{x} {base - h} L{x + w * 0.45} {base - h * 0.62} L{x - w * 0.45} {base - h * 0.62} Z" fill="#FFFFFF" stroke="{LINE}" stroke-width="1"/>')


def pale_sun(x, y, r):
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFF0C4" stroke="#EED9A0" stroke-width="1.3"/>'
    for k in range(10):
        a = 2 * math.pi * k / 10
        s += (f'<path d="M{x + (r + 4) * math.cos(a):.1f} {y + (r + 4) * math.sin(a):.1f} L{x + (r + 9) * math.cos(a):.1f} '
              f'{y + (r + 9) * math.sin(a):.1f}" stroke="#EED9A0" stroke-width="1.8" stroke-linecap="round"/>')
    return s


def flake(x, y, r):
    arms = "".join(f"M{x} {y} L{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f} " for a in [k * math.pi / 3 for k in range(6)])
    return f'<path d="{arms}" stroke="#BCD5EA" stroke-width="1.4" fill="none" stroke-linecap="round"/>'


def scene_seasons():
    s = sky("#F3F8FC")
    bands = [("#E3F3DA", 0, 125), ("#FFF6D6", 125, 250), ("#FCE6D2", 250, 375), ("#EAF3FA", 375, 500)]
    for col, x0, x1 in bands:
        s += f'<rect x="{x0}" y="158" width="{x1 - x0}" height="30" fill="{col}"/>'
    s += f'<path d="M0 158 L500 158" stroke="{LINE}" stroke-width="1.2"/>'
    s += blossom_tree(40, 160, 92) + blossom_tree(100, 160, 64)
    s += pale_sun(146, 52, 15)
    s += fall_tree(372, 160, 70)
    for x, y, a in [(352, 70, 20), (392, 104, 70), (360, 128, -30)]:
        s += f'<path d="M{x} {y - 5} Q{x + 6} {y} {x} {y + 5} Q{x - 6} {y} {x} {y - 5} Z" fill="#F6BE97" stroke="{LINE}" stroke-width="0.9" transform="rotate({a} {x} {y})"/>'
    s += snowy_pine(432, 160, 96) + snowy_pine(476, 160, 66)
    for x, y in [(412, 40), (468, 30), (452, 84), (488, 108), (410, 118)]:
        s += flake(x, y, 4.5)
    return s


def scene_hills():
    s = sky("#F5F7FB")
    cols = ["#E3F3DA", "#FFF6D6", "#FCE6D2", "#EAF3FA"]
    for i, col in enumerate(cols):                        # rolling hills, one season each
        x0 = i * 125
        s += (f'<path d="M{x0 - 20} 188 Q{x0 + 62} {128 if i in (0, 3) else 150} {x0 + 145} 188 Z" fill="{col}" '
              f'stroke="{LINE}" stroke-width="1.2"/>')
    s += blossom_tree(56, 166, 70) + pale_sun(140, 40, 13)
    s += fall_tree(366, 172, 56) + snowy_pine(444, 160, 80)
    for x, y in [(20, 40), (36, 92), (112, 106)]:
        s += f'<circle cx="{x}" cy="{y}" r="2.4" fill="#F9D3E1" stroke="#F0B6CB" stroke-width="0.8"/>'
    for x, y in [(472, 36), (490, 80), (420, 60)]:
        s += flake(x, y, 4)
    return s


SCENES = {"balls": scene_balls, "confetti": scene_confetti, "fireworks": scene_fireworks,
          "finale": scene_finale, "seasons": scene_seasons, "hills": scene_hills}
