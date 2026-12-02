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
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMOKE = ["shortcuts", "patterns", "player"]      # quick, single size, and they touch most of the app


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def py39():
    """Every Python file parses as Python 3.9 (the oldest version the engine supports)."""
    bad = []
    for f in ["generate.py"] + glob.glob(os.path.join(ROOT, "engine", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.py")) \
            + glob.glob(os.path.join(ROOT, "library", "*", "*.py")):
        path = os.path.join(ROOT, f)
        try:
            ast.parse(open(path, encoding="utf-8").read(), filename=f, feature_version=(3, 9))
        except SyntaxError as e:
            bad.append(f"{os.path.relpath(path, ROOT)}:{e.lineno}: {e.msg} (must run on Python 3.9)")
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
            # node prints "file:LINE" then the line, a caret and the message; map LINE back to caller.py
            m = re.search(r":(\d+)\n(.*)\n.*\n\n?(SyntaxError.*)", out)
            if m:
                src = open(os.path.join(ROOT, "engine", "caller.py"), encoding="utf-8").read().split("\n")
                hit = next((n + 1 for n, line in enumerate(src) if m.group(2).strip() and m.group(2).strip() in line), None)
                bad.append(f"page script {i + 1}: {m.group(3)} at engine/caller.py:{hit or '?'}: {m.group(2).strip()[:120]}")
            else:
                bad.append(f"page script {i + 1}: " + out[-400:])
    return bad


def main():
    args = [a for a in sys.argv[1:]]
    full = bool(args) and args[0] == "full"
    tests = args[1:] if full else args
    t0 = time.time()
    steps = []

    # The library check runs first, against the committed game.json files, before anything is rebuilt.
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
    steps += ["static", library]
    ui = ([] if full else sorted(set(SMOKE + tests)))
    rc, out = run([sys.executable, "tests/run_ui.py", "--no-build"] + ui)
    if rc:
        print(out)
        sys.exit(1)
    steps.append(out.split(":", 1)[-1].strip())
    print(f"{'FULL' if full else 'FAST'} ok in {time.time() - t0:.0f}s: " + "; ".join(steps))


if __name__ == "__main__":
    main()
