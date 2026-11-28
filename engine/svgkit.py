"""Shared drawing kit used by every theme.

Two ideas live here:

1. DRAWING STYLE is baked into a theme's icons when they are drawn (e.g. the
   Christmas pack is flat cartoon clip-art with a dark rounded outline). The
   theme.json "drawing" block records it so new icons for that theme match.
   wrap_icon() applies the theme's shared outline to every icon.

2. FINISH is applied at print time to any theme, without redrawing:
     color      as drawn
     pastel     colors blended 45% toward white, softer ink
     grayscale  brightness only - for black & white printers
     coloring   ink lines kept, fills faded to near-white - a coloring page
     sketch     hand-drawn look: lines get a slight wobble (SVG turbulence filter)
"""
import math
import re

FINISHES = ("color", "pastel", "grayscale", "coloring", "sketch")


def star_pts(cx, cy, R1, r1, n=5, rot=-90):
    """Corner points for an n-pointed star (outer radius R1, inner r1) as an SVG points string."""
    pts = []
    for i in range(n * 2):
        rad = R1 if i % 2 == 0 else r1
        a = math.radians(rot + i * 180 / n)
        pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return " ".join(pts)


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in rgb)


def recolor(hex_color, finish):
    if finish in ("color", "sketch"):
        return hex_color
    r, g, b = _rgb(hex_color)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if finish == "pastel":
        return "#5C5C66" if lum < 55 else _hex(v + (255 - v) * 0.45 for v in (r, g, b))
    if finish == "grayscale":
        return _hex((lum, lum, lum))
    if finish == "coloring":
        if lum < 55:
            return "#2B2B2B"
        v = 255 - (255 - lum) * 0.16
        return _hex((v, v, v))
    raise ValueError(f"unknown finish {finish!r}; choose from {FINISHES}")


def restyle(markup, finish):
    """Swap every #RRGGBB color in the markup according to the finish."""
    if finish in ("color", "sketch"):
        return markup
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: recolor(m.group(0), finish), markup)


SKETCH_FILTER = ('<defs><filter id="sketch" x="-5%" y="-5%" width="110%" height="110%">'
                 '<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3"/>'
                 '<feDisplacementMap in="SourceGraphic" scale="2.6"/></filter></defs>')


def wrap_icon(markup, finish="color", outline="#2B2B2B", width=2.5, cls="ico"):
    """Wrap one icon's inner markup in an <svg> with the theme's outline and the chosen finish."""
    body = (f'<g stroke="{outline}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round">'
            f'{markup}</g>')
    body = restyle(body, finish)
    if finish == "sketch":
        body = SKETCH_FILTER + f'<g filter="url(#sketch)">{body}</g>'
    return f'<svg class="{cls}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def wrap_scene(markup, uid, finish="color", w=500, h=188):
    """Wrap a header scene. Gradient ids are made unique per card so two scenes on one sheet don't clash."""
    body = markup.replace('id="sky"', f'id="sky_{uid}"').replace("url(#sky)", f"url(#sky_{uid})")
    return (f'<svg class="scene" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" '
            f'xmlns="http://www.w3.org/2000/svg">{restyle(body, finish)}</svg>')
