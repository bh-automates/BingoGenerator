#!/usr/bin/env python3
"""The two checks. Each prints one line when everything passes, and only what failed otherwise.

    python3 tests/check.py                  # FAST, after each edit (~5 s): rebuild, Python 3.9 syntax,
                                            #   the page's JavaScript parses, library check, smoke browser tests
    python3 tests/check.py layout facts     # FAST plus these browser tests (every size they list)
    python3 tests/check.py full             # FULL, before saying a change is done (~1 min):
                                            #   rebuild, static checks, library check, every browser test, QR, sw.js

Exit status 0 = pass. The underlying scripts still work on their own (add -v to run_ui.py for a line per run).
"""
import ast
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import source   # noqa: E402  (the caller page's source: src/, joined in src/order.txt's order)

SMOKE = ["shortcuts", "patterns", "player"]      # quick, single size, and they touch most of the app
# Size limits, in bytes. Every guest phone downloads the page, so growth should be a decision and
# not a surprise: when a new theme or feature goes over, slim it down, or ask the owner before
# raising the limit (bingo-dev's Ask-first list). At the time these were set the library page was 2.74 MB (1.69 MB of
# it the Standard Bingo theme's four drawing styles) and the biggest single-set page 1.12 MB.
PAGE_LIMIT = 3_000_000       # index.html, the library caller with every saved set
SET_PAGE_LIMIT = 1_250_000   # any one set's caller.html


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def same_quote_fstrings(src):
    """Lines with a string inside an f-string that reuses an enclosing f-string's quote, e.g. f"{"a"}":
    fine from Python 3.12 but a syntax error before. (On 3.11 and older, ast.parse already rejects it.)"""
    import io, tokenize
    if not hasattr(tokenize, "FSTRING_START"):
        return []
    quote = lambda tok: tok.lstrip("rRbBuUfF")[:3] if tok.lstrip("rRbBuUfF")[:3] in ('"""', "'''") else tok.lstrip("rRbBuUfF")[:1]
    open_q, lines = [], []
    try:
        for t in tokenize.generate_tokens(io.StringIO(src).readline):
            if t.type in (tokenize.STRING, tokenize.FSTRING_START) and open_q and quote(t.string) in open_q:
                lines.append(t.start[0])
            if t.type == tokenize.FSTRING_START:
                open_q.append(quote(t.string))
            elif t.type == tokenize.FSTRING_END and open_q:
                open_q.pop()
    except (tokenize.TokenError, SyntaxError):
        pass
    return lines


def py39():
    """Every Python file parses as Python 3.9 (the oldest version the engine supports). ast with
    feature_version catches newer grammar (match, except*, type parameters); nested same-quote
    f-strings are checked separately. Not caught: `int | None` annotations evaluated at runtime."""
    bad = []
    for f in ["generate.py"] + glob.glob(os.path.join(ROOT, "engine", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.py")) \
            + glob.glob(os.path.join(ROOT, "library", "*", "*.py")):
        path = os.path.join(ROOT, f)
        src = open(path, encoding="utf-8").read()
        try:
            ast.parse(src, filename=f, feature_version=(3, 9))
        except SyntaxError as e:
            bad.append(f"{os.path.relpath(path, ROOT)}:{e.lineno}: {e.msg} (must run on Python 3.9)")
        for n in same_quote_fstrings(src):
            bad.append(f"{os.path.relpath(path, ROOT)}:{n}: a string inside an f-string reuses its quote (needs Python 3.12; use the other quote)")
    return bad


def source_line(code, line_no, text, which=0):
    """Where line `line_no` of the built page's script `code` was written, as src/<file>:<line>.
    Everything the build fills into the script sits near its top, so the line is found by counting
    back from the script's end, which is the same in the page and in src/: that gives the very
    line node named, even when other lines read the same. If the text there isn't the text node
    reported, the answer is the first script file that has the text; a line the build filled in
    is in none (src/?)."""
    where = []                      # one (file, line number, text) per line of the joined page
    for rel in source.listed():
        where += [(rel, n, line) for n, line in enumerate(source.read(rel).split("\n")[:-1], 1)]
    scripts = list(re.finditer(r"<script>(.*?)</script>", "".join(line + "\n" for _, _, line in where), re.S))
    if which < len(scripts):
        m = scripts[which]
        first = m.string.count("\n", 0, m.start(1))                # the page line the script starts on
        at = first + m.group(1).count("\n") - (code.count("\n") - (line_no - 1))
        if first <= at < len(where) and text and text in where[at][2]:
            return f"src/{where[at][0]}:{where[at][1]}"
    for rel, n, line in where:
        if rel.endswith(".js") and text and text in line:
            return f"src/{rel}:{n}"
    return "src/?"


def source_list():
    """src/order.txt and the files in src/ agree: every listed file exists and is listed once, and
    every file in src/ is listed (a file left off the list would silently drop out of the page).
    Each folder's README.md and order.txt itself are the only files that aren't part of the page;
    files a computer leaves behind (.DS_Store, an editor's backup~) are not counted."""
    bad = []
    names = source.listed()
    for rel in sorted(set(names)):
        if names.count(rel) > 1:
            bad.append(f"src/order.txt lists {rel} {names.count(rel)} times")
        if not re.fullmatch(r"[\w.-]+(/[\w.-]+)*", rel) or ".." in rel.split("/"):
            bad.append(f"src/order.txt lists {rel}: a line must be a path inside src/, written with forward slashes")
        elif not os.path.isfile(os.path.join(source.SRC, *rel.split("/"))):
            bad.append(f"src/order.txt lists {rel}, which isn't in src/")
    for base, _dirs, files in os.walk(source.SRC):
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(base, f), source.SRC).replace(os.sep, "/")
            if rel != "order.txt" and f != "README.md" and not f.startswith(".") and not f.endswith("~") and rel not in names:
                bad.append(f"src/{rel} isn't in src/order.txt, so it isn't in the page")
    return bad


def js_syntax():
    """The caller page's scripts parse (a syntax error otherwise shows up as every browser test timing out)."""
    page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    bad = []
    for i, code in enumerate(re.findall(r"<script>(.*?)</script>", page, re.S)):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(code)
        rc, out = run(["node", "--check", f.name])
        os.unlink(f.name)
        if rc:
            # node prints "file:LINE" then the line, a caret and the message; map LINE back to its file in src/
            m = re.search(r":(\d+)\n(.*)\n.*\n\n?(SyntaxError.*)", out)
            if m:
                at = source_line(code, int(m.group(1)), m.group(2).strip(), i)
                bad.append(f"page script {i + 1}: {m.group(3)} at {at}: {m.group(2).strip()[:120]}")
            else:
                bad.append(f"page script {i + 1}: " + out[-400:])
    return bad


def page_size():
    """The built pages stay under their size limits (PAGE_LIMIT, SET_PAGE_LIMIT above)."""
    bad = []
    pages = [("index.html", PAGE_LIMIT)] + [(os.path.relpath(f, ROOT), SET_PAGE_LIMIT) for f in
                                            sorted(glob.glob(os.path.join(ROOT, "library", "*", "generations", "*", "caller.html")))]
    for rel, limit in pages:
        size = os.path.getsize(os.path.join(ROOT, rel))
        if size > limit:
            bad.append(f"{rel} is {size / 1e6:.2f} MB, over its {limit / 1e6:.2f} MB limit")
    return bad


def page_data():
    """The data built into index.html joins up: every saved set finds its theme's pictures in its own
    drawing style, every header scene, and every card square in its own columns; a fun fact always
    belongs to a picture in the set. (A set that can't find a picture shows an empty square.)"""
    page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    m = re.search(r"const DATA = (\{.*?\});\n", page, re.S)
    if not m:
        return ["index.html: the game data (const DATA = ...) wasn't found"]
    data = json.loads(m.group(1).replace("<\\/", "</"))
    bad = []
    for g in data["games"]:
        theme = data["themes"].get(g["theme"])
        key = (g["style"] + "/" if g.get("style") else "") + (g.get("finish") or "color")   # art_key() in caller.py
        if not theme or key not in theme["art"]:
            bad.append(f"{g['id']}: no pictures for its drawing style '{key}' in theme '{g['theme']}'")
            continue
        art = theme["art"][key]
        names = [n for L in g["letters"] for n in g["columns"][L]]
        if len(names) != len(set(names)):
            bad.append(f"{g['id']}: a picture is in more than one column")
        missing = sorted(set(names) - set(art["icons"]))
        if missing:
            bad.append(f"{g['id']}: pictures with no drawing: {missing}")
        scenes = [sc for sc in g.get("scenes", []) if sc not in art["scenes"]]
        if scenes:
            bad.append(f"{g['id']}: header scenes with no drawing: {scenes}")
        stray = sorted(set(g.get("facts", {})) - set(names))
        if stray:
            bad.append(f"{g['id']}: fun facts for pictures that aren't in the set: {stray}")
        for no, card in enumerate(g["cards"], 1):
            wrong = [n for i, n in enumerate(card) if n is not None and n not in g["columns"][g["letters"][i % 5]]]
            if len(card) != 25 or wrong:
                bad.append(f"{g['id']} card {no}: squares that aren't in their letter's column: {wrong or len(card)}")
                break
    return bad


def tour_page():
    """How It Works (tour.html): every local picture and link it uses exists, every file in tour/ is
    used (no dead weight in the repo), and every image has alt text."""
    path = os.path.join(ROOT, "tour.html")
    if not os.path.exists(path):
        return []
    page = open(path, encoding="utf-8").read()
    bad = []
    refs = set(re.findall(r'(?:src|href)="([^"#:]+)"', page)) - {"./"}
    for ref in sorted(refs):
        if not os.path.exists(os.path.join(ROOT, ref)):
            bad.append(f"tour.html uses {ref}, which isn't in the repo")
    used = {r for r in refs if r.startswith("tour/")}
    pics = os.path.join(ROOT, "tour")
    for f in (sorted(os.listdir(pics)) if os.path.isdir(pics) else []):
        if not f.startswith(".") and "tour/" + f not in used:
            bad.append(f"tour/{f} isn't used by tour.html")
    for m in re.finditer(r"<img\b[^>]*>", page):
        if 'alt="' not in m.group(0):
            bad.append("tour.html: an image has no alt text: " + m.group(0)[:80])
    return bad


def main():
    args = [a for a in sys.argv[1:]]
    full = bool(args) and args[0] == "full"
    tests = args[1:] if full else args
    t0 = time.time()
    steps = []

    # Nothing builds unless src/order.txt and the files in src/ agree, so that comes before everything.
    bad = source_list()
    if bad:
        print("FAIL page source (src/):\n  " + "\n  ".join(bad))
        sys.exit(1)
    # The library check runs next, against each set's committed cards.json, before anything is rebuilt.
    rc, out = run([sys.executable, "tests/check_library.py"])
    if rc:
        print(out)
        sys.exit(1)
    library = out.split(":", 1)[-1].strip().rstrip(".")
    bad = py39()
    if bad:
        print("FAIL python 3.9:\n  " + "\n  ".join(bad))
        sys.exit(1)
    rc, out = run([sys.executable, "generate.py", "index"])
    if rc:
        print("FAIL rebuild (python3 generate.py index):\n" + out[-2000:])
        sys.exit(1)
    bad = js_syntax()
    if bad:
        print("FAIL page js:\n  " + "\n  ".join(bad))
        sys.exit(1)
    bad = tour_page()
    if bad:
        print("FAIL How It Works page:\n  " + "\n  ".join(bad))
        sys.exit(1)
    bad = page_size()
    if bad:
        print("FAIL page size:\n  " + "\n  ".join(bad))
        sys.exit(1)
    bad = page_data()
    if bad:
        print("FAIL page data:\n  " + "\n  ".join(bad))
        sys.exit(1)
    steps += ["static", library]
    ui = ([] if full else sorted(set(SMOKE + tests)))
    rc, out = run([sys.executable, "tests/run_ui.py", "--no-build"] + ui)
    if rc:
        print(out)
        sys.exit(1)
    steps.append(out.splitlines()[-1].split(":", 1)[-1].strip())
    steps += [line.strip() for line in out.splitlines() if line.startswith("SKIP")]   # e.g. no OpenCV for the QR check
    print(f"{'FULL' if full else 'FAST'} ok in {time.time() - t0:.0f}s: " + "; ".join(steps))


if __name__ == "__main__":
    main()
