"""The fonts, one row per face. The files are in fonts/ at the top of the repo, with their licences
in fonts/licenses/ (see fonts/README.md for where each came from).

Printed sheets carry their fonts inside the page (font_face_css() below), so a set prints in the
same fonts on any computer, whatever it has installed. The browser tests give the caller page the
same files, so they never ask Google for a font. The live caller still loads its fonts from Google
Fonts; that is the one outside service it uses.

To use a new font in a theme's look or pictures: add its file and licence to fonts/, a row here,
and a line in fonts/README.md. A font-family whose first name has no row stops the build
(unknown_families() below), and tests/check_library.py fails the theme.
"""
import base64
import os
import re

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")

# family, weight (one number, or "low high" for a variable font), style, file, licence (in fonts/licenses/)
FONTS = [
    ("Archivo Black",   "400",     "normal", "ArchivoBlack-Regular.ttf",       "OFL-ArchivoBlack.txt"),   # FREE, titles in some themes
    ("Bitter",          "100 900", "normal", "Bitter-Variable.ttf",            "OFL-Bitter.txt"),         # the B-I-N-G-O letters
    ("Fira Sans",       "500",     "normal", "FiraSans-Medium.ttf",            "OFL-FiraSans.txt"),       # picture names
    ("Fira Sans",       "800",     "normal", "FiraSans-ExtraBold.ttf",         "OFL-FiraSans.txt"),       # words inside some pictures
    ("Inter",           "100 900", "normal", "Inter-Variable.ttf",             "OFL-Inter.txt"),          # the caller app's text
    ("Lora",            "400 700", "normal", "Lora-Variable.ttf",              "OFL-Lora.txt"),           # titles
    ("Lora",            "400 700", "italic", "Lora-Italic-Variable.ttf",       "OFL-Lora.txt"),
    ("Poppins",         "400",     "normal", "Poppins-Regular.ttf",            "OFL-Poppins.txt"),        # small print on the sheets
    ("TeX Gyre Chorus", "500",     "normal", "TeXGyreChorus-MediumItalic.otf", "GUST-Font-License-TeXGyreChorus.txt"),   # script line under FREE
    ("DejaVu Sans",     "400",     "normal", "DejaVuSans.ttf",                 "LICENSE-DejaVuSans.txt"), # symbols the others lack (the scissors)
]
FAMILIES = sorted({row[0] for row in FONTS})
GENERIC = {"serif", "sans-serif", "cursive", "monospace", "fantasy", "system-ui", "inherit"}


def named_families(text):
    """Every font-family in a page's styles and pictures (font-family: in CSS, font-family="" on a
    picture's words) -> one list of names per declaration, first choice first."""
    return [[n.strip(" '\"") for n in value.split(",")]
            for value in re.findall(r"font-family\s*[:=]\s*[\"']?([^;\"}]+)", text)]


def unknown_families(text):
    """First-choice fonts that the page names but the table lacks. Later names in a list are only
    fallbacks; the first is the font the page means to be set in, so it has to come with the repo."""
    return sorted({names[0] for names in named_families(text) if names[0] and names[0] not in FAMILIES and names[0] not in GENERIC})


def font_face_css(families=None, faces=None):
    """@font-face rules with each font file built in: for the families named (default: all), or
    for exactly the faces given as (family, weight, style, file) rows."""
    rows = faces if faces is not None else [r[:4] for r in FONTS if families is None or r[0] in families]
    rules = []
    for family, weight, style, name in rows:
        with open(os.path.join(FONT_DIR, name), "rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
        kind, mime = ("opentype", "font/otf") if name.endswith(".otf") else ("truetype", "font/ttf")
        rules.append(f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
                     f"src:url(data:{mime};base64,{data}) format('{kind}')}}")
    return "\n".join(rules)
