"""The files that make the library caller an installable app: icons, manifest, offline worker."""
import glob
import hashlib
import json
import os
import shutil
import subprocess

from . import built_files
from .built_files import ROOT, put
from .caller import app_icon_svg
from .theme import LIBRARY


def write_app_files(page):
    """Make the library caller installable (GitHub Pages): app icons, manifest, offline service worker.
    page: the library caller's HTML; with the tour and the other kept files it names the offline cache."""
    app = os.path.join(ROOT, "app")
    for name, maskable in (("icon.svg", False), ("icon-maskable.svg", True)):
        put(os.path.join(app, name), app_icon_svg(maskable))
    # PNG icons need a rasteriser; if none is installed the committed PNGs are kept as they are.
    rsvg = shutil.which("rsvg-convert")
    if rsvg and not built_files.DRY:
        for out, src, size in (("icon-192.png", "icon.svg", 192), ("icon-512.png", "icon.svg", 512),
                               ("icon-maskable-512.png", "icon-maskable.svg", 512), ("apple-touch-icon.png", "icon-maskable.svg", 180)):
            subprocess.run([rsvg, "-w", str(size), "-h", str(size), "-o", os.path.join(app, out), os.path.join(app, src)], check=True)
    manifest = {
        "id": "./", "name": "Picture Bingo Caller", "short_name": "Bingo Caller",
        "description": "Call picture bingo games: random calls, read-aloud, master board and card checker.",
        "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
        "background_color": "#ffffff", "theme_color": "#C8102E",
        "icons": [{"src": "app/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "app/icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "app/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
                  {"src": "app/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }
    put(os.path.join(ROOT, "manifest.webmanifest"), json.dumps(manifest, indent=2))
    # worked out after the icons above are written, so a second build gives the same name
    version = hashlib.sha1(page.encode() + tour_bytes() + kept_files_digest()).hexdigest()[:10]
    put(os.path.join(ROOT, "sw.js"), SERVICE_WORKER.replace("__VERSION__", version))
    print("app    -> manifest.webmanifest, sw.js, app/ icons")


# Offline support for the installed app. The page itself is fetched fresh when online
# (so new sets show up), PDFs/game files/fonts are cached the first time they're opened.
def kept_files_digest():
    """A digest of the other files the offline worker keeps once opened (each saved set's PDFs and
    game.json, and the app icons). It goes into the cache name with the page and the tour, so a
    reprinted PDF or a changed icon reaches installed phones even when the page itself is unchanged."""
    h = hashlib.sha1()
    paths = sorted(glob.glob(os.path.join(LIBRARY, "*", "generations", "*", "*.pdf"))
                   + glob.glob(os.path.join(LIBRARY, "*", "generations", "*", "game.json"))
                   + glob.glob(os.path.join(ROOT, "app", "*")))
    for path in paths:
        h.update(os.path.relpath(path, ROOT).replace(os.sep, "/").encode())
        with open(path, "rb") as f:
            h.update(hashlib.sha1(f.read()).digest())
    return h.digest()


def tour_bytes():
    """The How It Works page (tour.html) and its pictures in tour/. They are not in the offline worker's
    install list (every guest phone that scans the QR code installs it); the worker saves them the first
    time the tour is opened. Their bytes go into the cache name so a changed picture is fetched again."""
    data = b""
    page = os.path.join(ROOT, "tour.html")
    if os.path.isfile(page):
        with open(page, "rb") as f:
            data += f.read()
    pics = os.path.join(ROOT, "tour")
    if os.path.isdir(pics):
        for name in sorted(os.listdir(pics)):
            if os.path.isfile(os.path.join(pics, name)):
                with open(os.path.join(pics, name), "rb") as f:
                    data += f.read()
    return data


# The offline worker's script is engine/offline_worker.js; `index` writes it as sw.js with
# __VERSION__ replaced by the cache name.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "offline_worker.js"), encoding="utf-8") as _f:
    SERVICE_WORKER = _f.read()
