"""Header scenes: light, pastel landscapes drawn behind the card title.

Each scene is a function returning SVG markup on a 500x188 canvas (the
engine wraps it). Keep the middle third fairly empty - the title sits there -
and use pale colors so the title stays the focus. Register scenes in SCENES.
"""
import random
from engine.svgkit import star_pts

VB_W, VB_H = 500, 188
LINE = "#B7CAD8"      # soft blue-gray outline
SNOW = "#FFFFFF"
HILL1, HILL2 = "#E8F1F8", "#F3F8FC"
PINE, PINE_LN = "#CFE6D6", "#97C0A5"
PINE_FAR = "#E1EEE6"


def sky(c1, c2):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{VB_W}" height="{VB_H}" fill="url(#sky)"/>')


def snowfall(seed, n=55, col="#D3E3EF"):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(4,496):.0f}" cy="{r.uniform(4,150):.0f}" r="{r.choice([1.4,1.8,2.2,2.6])}" fill="{col}"/>' for _ in range(n))


def pine(x, base, h, fill=PINE, line=PINE_LN, snow=True, sw=1.4):
    """Frosted pine: 3 tiers, white snow caps on each tier."""
    w = h * 0.62
    out = [f'<rect x="{x - h*0.05:.1f}" y="{base - h*0.12:.1f}" width="{h*0.1:.1f}" height="{h*0.12:.1f}" fill="#E3D2C3" stroke="{line}" stroke-width="{sw}"/>']
    tiers = [(0.0, 0.48, 0.55), (0.25, 0.74, 0.78), (0.48, 1.0, 1.0)]  # (top frac, bottom frac, width frac)
    for t, b, wf in reversed(tiers):
        ty, by, hw = base - h + t*h*0.88, base - h*0.12 - (1-b)*h*0.6, w*wf/2
        out.append(f'<path d="M{x:.1f} {ty:.1f} L{x+hw:.1f} {by:.1f} L{x-hw:.1f} {by:.1f} Z" fill="{fill}" stroke="{line}" stroke-width="{sw}" stroke-linejoin="round"/>')
        if snow:
            sy = ty + (by-ty)*0.42
            sw2 = hw*0.42
            out.append(f'<path d="M{x:.1f} {ty:.1f} L{x+sw2:.1f} {sy:.1f} Q{x+sw2*0.5:.1f} {sy-3:.1f} {x:.1f} {sy+2:.1f} Q{x-sw2*0.5:.1f} {sy-3:.1f} {x-sw2:.1f} {sy:.1f} Z" fill="{SNOW}" stroke="{line}" stroke-width="{sw*0.8}" stroke-linejoin="round"/>')
            out.append(f'<path d="M{x-hw+3:.1f} {by-1.5:.1f} L{x+hw-3:.1f} {by-1.5:.1f}" stroke="{SNOW}" stroke-width="2.2" stroke-linecap="round"/>')
    return "".join(out)


def house(x, base, w, h, wall, roof_snow=True, chimney=False, line="#D2B8A8"):
    rh = h * 0.55
    out = []
    if chimney:
        out.append(f'<rect x="{x+w*0.62:.1f}" y="{base-h-rh*0.75:.1f}" width="{w*0.13:.1f}" height="{rh*0.6:.1f}" fill="{wall}" stroke="{line}" stroke-width="1.3"/>')
        out.append(f'<path d="M{x+w*0.68:.1f} {base-h-rh*0.8:.1f} q-6 -8 0 -14 q6 -6 0 -14" fill="none" stroke="#D5DEE6" stroke-width="2.2" stroke-linecap="round"/>')
    out.append(f'<rect x="{x:.1f}" y="{base-h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{wall}" stroke="{line}" stroke-width="1.3"/>')
    out.append(f'<path d="M{x-4:.1f} {base-h:.1f} L{x+w/2:.1f} {base-h-rh:.1f} L{x+w+4:.1f} {base-h:.1f} Z" fill="{SNOW if roof_snow else wall}" stroke="{LINE}" stroke-width="1.3" stroke-linejoin="round"/>')
    ww = w * 0.22
    out.append(f'<rect x="{x+w*0.15:.1f}" y="{base-h*0.72:.1f}" width="{ww:.1f}" height="{ww:.1f}" fill="#FFF1BF" stroke="{line}" stroke-width="1.1"/>')
    out.append(f'<rect x="{x+w*0.6:.1f}" y="{base-h*0.55:.1f}" width="{w*0.22:.1f}" height="{h*0.55:.1f}" fill="#EBC9BE" stroke="{line}" stroke-width="1.1"/>')
    return "".join(out)


def scene_hills():
    s = [sky("#E4EFF7", "#FBFDFF"), snowfall(1)]
    s.append(f'<circle cx="452" cy="34" r="15" fill="#FFF7DD" stroke="#EADDB2" stroke-width="1.4"/>')
    s.append(f'<path d="M0 128 Q70 96 150 118 Q240 88 330 116 Q420 90 500 112 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.5"/>')
    for x, b, h in [(36, 116, 26), (58, 112, 20), (288, 112, 22), (470, 110, 24)]:
        s.append(pine(x, b, h, sw=1.1))
    s.append(f'<path d="M0 152 Q100 120 210 146 Q300 126 380 142 Q450 126 500 138 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.5"/>')
    s.append(house(410, 140, 34, 22, "#F5E1D8", chimney=True))
    s.append(pine(462, 146, 34))
    s.append(pine(20, 156, 40))
    s.append(f'<path d="M0 172 Q130 150 250 168 Q380 152 500 170 L500 188 L0 188 Z" fill="{SNOW}" stroke="{LINE}" stroke-width="1.5"/>')
    return "".join(s)


def scene_forest():
    s = [sky("#E7EEF8", "#FBFCFF"), snowfall(2, 60)]
    # far row of soft pines
    r = random.Random(7)
    far = "".join(pine(x, 150 + r.uniform(-4, 4), r.uniform(30, 44), fill=PINE_FAR, line="#C8DDD0", snow=True, sw=1.0)
                  for x in range(10, 500, 26))
    s.append(far)
    s.append(f'<path d="M0 150 Q125 140 250 148 Q375 156 500 146 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.4"/>')
    # framing frosted pines, larger at the edges, small in the middle
    for x, b, h in [(18, 186, 120), (62, 182, 92), (100, 178, 62), (138, 172, 40), (170, 168, 28),
                    (330, 168, 28), (362, 172, 40), (400, 178, 62), (438, 182, 92), (482, 186, 120)]:
        s.append(pine(x, b, h))
    s.append(f'<path d="M0 176 Q120 166 250 174 Q380 182 500 172 L500 188 L0 188 Z" fill="{SNOW}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


def _reindeer(x, y, c):
    return (f'<g fill="{c}" stroke="{c}" stroke-width="1.2" stroke-linecap="round">'
            f'<ellipse cx="{x}" cy="{y}" rx="6" ry="2.8"/><path d="M{x+5} {y-1} L{x+8} {y-5}" fill="none"/>'
            f'<circle cx="{x+8.5}" cy="{y-5.5}" r="1.8"/><path d="M{x+8} {y-7} l-1 -3 M{x+9} {y-7} l2 -3" fill="none"/>'
            f'<path d="M{x-4} {y+2} l-2 4 M{x-2} {y+2} l1 4 M{x+3} {y+2} l-1 4 M{x+5} {y+2} l2 4" fill="none"/></g>')


def scene_village():
    s = [sky("#E2EBF6", "#FBFCFF"), snowfall(3, 50)]
    s.append(f'<circle cx="430" cy="44" r="26" fill="#FFF8E1" stroke="#EADDB2" stroke-width="1.4"/>')
    c = "#AFC2D3"
    sleigh = (f'<path d="M378 52 Q372 52 373 57 L376 63 L398 63 Q404 63 405 57 L400 58 L385 58 L383 52 Z" fill="{c}"/>'
              f'<path d="M372 66 L402 66 Q407 66 407 62" fill="none" stroke="{c}" stroke-width="1.6"/>'
              f'<path d="M402 58 L462 40" stroke="{c}" stroke-width="0.9"/>')
    s.append(sleigh + _reindeer(420, 52, c) + _reindeer(438, 47, c) + _reindeer(456, 42, c))
    s.append(f'<path d="M0 140 Q120 128 250 138 Q380 126 500 136 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.4"/>')
    # church (left side, clear of the title)
    cx = 62
    s.append(f'<rect x="{cx-15}" y="108" width="30" height="40" fill="#F1ECF6" stroke="#C9BEDA" stroke-width="1.3"/>'
             f'<path d="M{cx-19} 108 L{cx} 78 L{cx+19} 108 Z" fill="{SNOW}" stroke="{LINE}" stroke-width="1.3" stroke-linejoin="round"/>'
             f'<path d="M{cx} 78 L{cx} 64 M{cx-5} 69 L{cx+5} 69" stroke="#C9BEDA" stroke-width="1.8" stroke-linecap="round"/>'
             f'<path d="M{cx-6} 148 L{cx-6} 132 Q{cx} 124 {cx+6} 132 L{cx+6} 148 Z" fill="#EBC9BE" stroke="#C9BEDA" stroke-width="1.1"/>'
             f'<circle cx="{cx}" cy="100" r="4.5" fill="#FFF1BF" stroke="#C9BEDA" stroke-width="1.1"/>')
    s.append(house(92, 156, 34, 24, "#F5E1D8", chimney=True))
    s.append(house(18, 160, 26, 18, "#E3E9F6", line="#BCC9E2"))
    s.append(house(386, 156, 34, 22, "#E2EFE3", line="#B6D1BB"))
    s.append(house(430, 160, 30, 20, "#F7EBD3", chimney=True, line="#DCC8A2"))
    for x, b, h in [(140, 166, 34), (366, 166, 34), (480, 176, 62)]:
        s.append(pine(x, b, h))
    s.append(f'<path d="M0 162 Q130 150 250 160 Q380 170 500 158 L500 188 L0 188 Z" fill="{SNOW}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


def scene_bethlehem():
    s = [sky("#E6E4F3", "#FBFAFF")]
    r = random.Random(11)
    s.append("".join(f'<circle cx="{r.uniform(5,495):.0f}" cy="{r.uniform(5,110):.0f}" r="{r.choice([1.2,1.6,2])}" fill="#E9D99B"/>' for _ in range(40)))
    # star with beam down to the stable (right side, clear of the title)
    s.append('<path d="M440 40 L404 150 L470 150 Z" fill="#FFF4C8" opacity="0.8"/>')
    s.append(f'<polygon points="{star_pts(440,36,22,5,4)}" fill="#FFE59A" stroke="#E4CC7E" stroke-width="1.3"/>')
    s.append(f'<polygon points="{star_pts(440,36,11,3,4,-45)}" fill="#FFF3C6" stroke="none"/>')
    s.append('<path d="M0 142 Q90 122 190 138 Q300 120 400 134 Q460 126 500 132 L500 188 L0 188 Z" fill="#F3EDE2" stroke="#D8CBB2" stroke-width="1.4"/>')
    # little town on the left
    town = ""
    for x, y, w, h, dome in [(14, 116, 30, 30, True), (40, 124, 26, 22, False), (64, 108, 28, 38, True), (90, 122, 24, 24, False), (112, 114, 26, 32, True)]:
        town += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#F6EBD8" stroke="#D9C3A0" stroke-width="1.3"/>'
        if dome:
            town += f'<path d="M{x+3} {y} Q{x+w/2} {y-w*0.75} {x+w-3} {y} Z" fill="#EFDFC2" stroke="#D9C3A0" stroke-width="1.3"/>'
        town += f'<rect x="{x+w*0.35}" y="{y+h*0.3}" width="{w*0.3}" height="{h*0.25}" fill="#FFF1BF" stroke="#D9C3A0" stroke-width="1"/>'
    s.append(town)
    # stable on the right
    s.append('<path d="M410 150 L410 124 L470 124 L470 150 Z" fill="#EEDCC0" stroke="#D2B48E" stroke-width="1.3"/>'
             '<path d="M402 126 L440 100 L478 126" fill="none" stroke="#C9A77D" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
             '<path d="M430 150 L430 134 Q440 126 450 134 L450 150 Z" fill="#FFEFB0" stroke="#D2B48E" stroke-width="1.2"/>')
    # a few sheep
    for x, y in [(340, 150), (362, 154), (300, 156)]:
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="8" ry="5" fill="#FFFFFF" stroke="#CFC3B0" stroke-width="1.2"/><circle cx="{x-8}" cy="{y-2}" r="2.6" fill="#D6CEC2" stroke="#CFC3B0" stroke-width="1"/>')
    s.append(pine(180, 150, 30, fill="#DCEAD9", line="#B4CDB4", snow=False))
    s.append('<path d="M0 166 Q130 154 250 164 Q380 174 500 162 L500 188 L0 188 Z" fill="#FFFFFF" stroke="#D8CBB2" stroke-width="1.4"/>')
    return "".join(s)


def _birch(x, base, h):
    out = [f'<rect x="{x-3.5}" y="{base-h}" width="7" height="{h}" rx="2" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.3"/>']
    r = random.Random(x)
    for i in range(5):
        y = base - h + 8 + i * h / 5.5
        out.append(f'<path d="M{x-3.5} {y:.0f} l{r.uniform(2,4):.1f} 0" stroke="#A7B4BF" stroke-width="2" stroke-linecap="round"/>')
    out.append(f'<path d="M{x} {base-h*0.6:.0f} l-12 -14 M{x} {base-h*0.75:.0f} l10 -12 M{x} {base-h*0.45:.0f} l12 -8" fill="none" stroke="{LINE}" stroke-width="1.6" stroke-linecap="round"/>')
    return "".join(out)


def scene_pond():
    s = [sky("#E3EEF8", "#FBFDFF"), snowfall(5, 50)]
    s.append(f'<path d="M0 132 Q100 116 220 128 Q340 114 500 126 L500 188 L0 188 Z" fill="{HILL1}" stroke="{LINE}" stroke-width="1.4"/>')
    for x, b, h in [(18, 140, 46), (48, 136, 32)]:
        s.append(pine(x, b, h))
    for x, b, h in [(436, 150, 70), (462, 154, 86), (486, 150, 64)]:
        s.append(_birch(x, b, h))
    s.append(f'<path d="M0 150 Q120 140 250 148 Q380 156 500 146 L500 188 L0 188 Z" fill="{HILL2}" stroke="{LINE}" stroke-width="1.4"/>')
    # frozen pond
    s.append('<ellipse cx="260" cy="168" rx="150" ry="16" fill="#D9ECF7" stroke="#AFC8DA" stroke-width="1.4"/>')
    s.append('<path d="M150 168 Q190 158 230 168 Q260 176 290 166 Q320 158 360 168" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>')
    s.append('<path d="M200 172 q20 -8 40 0 q-20 8 -40 0" fill="none" stroke="#FFFFFF" stroke-width="1.6"/>')
    # snowman on the left bank
    s.append(f'<circle cx="96" cy="158" r="13" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.4"/>'
             f'<circle cx="96" cy="140" r="9" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.4"/>'
             '<path d="M88 146 Q96 150 104 146" fill="none" stroke="#E7A6A6" stroke-width="3"/>'
             '<rect x="89" y="126" width="14" height="6" fill="#C9CFD8" stroke="#AEB6C2" stroke-width="1"/><rect x="86" y="131" width="20" height="2.5" fill="#C9CFD8"/>'
             '<path d="M96 140 l6 1.5 l-6 1.5 Z" fill="#F7C49B"/>'
             '<path d="M84 156 l-12 -8 M108 156 l12 -8" stroke="#D3BCA6" stroke-width="1.8" stroke-linecap="round"/>')
    s.append(f'<path d="M0 178 Q130 172 250 180 Q380 186 500 176 L500 188 L0 188 Z" fill="{SNOW}" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(s)


SCENES = {"hills": scene_hills, "forest": scene_forest, "village": scene_village, "bethlehem": scene_bethlehem, "pond": scene_pond}
