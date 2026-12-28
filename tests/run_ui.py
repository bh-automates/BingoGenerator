#!/usr/bin/env python3
"""Browser tests for the caller app (index.html), run in headless Chrome.

    python3 tests/run_ui.py              # rebuild index.html, then run every test
    python3 tests/run_ui.py --no-build   # test the index.html that's already there
    python3 tests/run_ui.py layout esc   # only tests whose file name contains these words
    python3 tests/run_ui.py --shots      # also save a screenshot per test and size to tests/ui/shots/
    python3 tests/run_ui.py -v           # a line per test and size (default: one summary line, plus failures)

How it works: each tests/ui/*.js file defines `async function test(t)`. The runner copies
index.html, adds tests/ui/harness.js and the test, and tests/ui_driver.js opens it in one headless
Chrome: each test and size in its own fresh browser context (clean storage), with a page of exactly
that size, on Chrome's virtual clock (waits take no real time), several at once. It reads the
results the page writes back. A test checks its own results with t.ok(name, condition, detail).
The QR check runs engine/qr.js in Node and decodes the codes with OpenCV (skipped if OpenCV isn't
installed).

Header lines a test can set (in its first comment block):
    // sizes: 390x701 844x247 1600x757     (page sizes in CSS px; default: 1300x757)
    // query: ?play=...                     (page URL query, e.g. player mode)
    // budget: 8000                         (ms of virtual page time to allow; default 9000)

Needs Google Chrome or Chromium (set CHROME=/path/to/chrome if it isn't found) and Node.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(ROOT, "tests", "ui")


def find_chrome():
    for c in [os.environ.get("CHROME"), "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]:
        if c and (shutil.which(c) or os.path.exists(c)):
            return shutil.which(c) or c
    sys.exit("Chrome not found. Install Google Chrome or set CHROME=/path/to/chrome.")


def header(src, key, default):
    m = re.search(r"^//\s*" + key + r":\s*(.+)$", src, re.M)
    return m.group(1).strip() if m else default


ERROR_CATCHER = ("window.__pageErrors = [];"
                 "addEventListener('error', e => { if (e.message) __pageErrors.push(e.message + ' (line ' + e.lineno + ')'); });"
                 "addEventListener('unhandledrejection', e => __pageErrors.push('promise: ' + (e.reason && e.reason.message || e.reason)));")


def build_page(test_src, harness):
    page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    before = header(test_src, "before", "")     # runs before the page's own script, e.g. to remove speech
    k = page.index("<head>") + len("<head>")
    # Every test also fails if the page's own scripts threw an error, whether or not the test was
    # looking there: this records them, and runTest() in harness.js turns them into a check.
    page = (page[:k] + "<script>" + ERROR_CATCHER + "</script>" + ("<script>" + before + "</script>" if before else "")
            + page[k:])
    # let tests reach the game data and a few internals (only in this test copy)
    hook = "let G = null, T = null,"
    i = page.index(hook)
    e = page.index("\n", i)
    page = page[:e + 1] + "window.__dbg = {get G() { return G; }, get games() { return DATA.games; }, get T() { return T; }, get called() { return called; }, toggle: n => toggleCall(n), load: g => load(g), pick: n => pickCard(n), pick2: n => pickCard(n, 1), rss: () => renderStageStatus(), setGoTo: f => { goTo = f; }, open: (text, name) => openGameText(text, name), gameLink: () => gameLink(), resetVoices: () => { voices = []; fillVoices.ids = undefined; document.getElementById('voiceSel').innerHTML = ''; fillVoices(); }};\n" + page[e + 1:]
    j = page.rindex("</body>")
    return page[:j] + "<script>\n" + harness + "\n" + test_src + "\nrunTest(test);\n</script>\n" + page[j:]


def qr_check():
    """Generate QR codes with engine/qr.js and decode them with OpenCV."""
    try:
        import cv2, numpy as np
    except ImportError:
        return None
    texts = ["hi", "https://bh-automates.github.io/BingoGenerator/?play=christmas%2F2026-11-27-christ-centered-30-cards&win=line,corners,x",
             "Ünïcödé ✓ bingo", "x" * 300]
    # every text with the automatic mask, plus one text with each of the 8 masks forced
    cases = [(t, None) for t in texts] + [(texts[1], k) for k in range(8)]
    js = ("const QR=require(%s);process.stdout.write(JSON.stringify(%s.map(([t,k])=>QR.matrix(t,k===null?undefined:k).map(r=>r.map(b=>b?1:0)))))"
          % (json.dumps(os.path.join(ROOT, "engine", "qr.js")), json.dumps(cases)))
    mats = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    readers = [lambda im: cv2.QRCodeDetector().detectAndDecode(im)[0]]          # a code passes if any reader decodes it:
    if hasattr(cv2, "QRCodeDetectorAruco"):                                     # readers differ in how they find codes,
        readers.append(lambda im: cv2.QRCodeDetectorAruco().detectAndDecode(im)[0])   # as phone cameras do
    if hasattr(cv2, "wechat_qrcode_WeChatQRCode"):
        readers.append(lambda im: (cv2.wechat_qrcode_WeChatQRCode().detectAndDecode(im)[0] or [""])[0])
    results = []
    for (t, k), m in zip(cases, mats):
        m = np.array(m, dtype=np.uint8)
        n = len(m)
        img = np.full((n + 8, n + 8), 255, np.uint8)
        img[4:4 + n, 4:4 + n] = 255 * (1 - m)
        img = cv2.resize(img, ((n + 8) * 8, (n + 8) * 8), interpolation=cv2.INTER_NEAREST)
        vals = [r(img) for r in readers]
        label = f"QR decodes ({len(t)} chars" + (f", mask {k})" if k is not None else ")")
        results.append({"name": label, "ok": t in vals, "detail": " / ".join(v[:40] for v in vals)})
    return results


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    verbose = "-v" in sys.argv
    t0, runs = time.time(), 0

    def report(name, size, res):
        nonlocal failed, total
        bad = [r for r in res if not r["ok"]]
        total += len(res)
        failed += len(bad)
        if bad or verbose:
            print(f"{'PASS' if not bad else 'FAIL'}  {name:<18} {size:<10} {len(res) - len(bad)}/{len(res)}")
        for r in bad:
            print(f"        x {r['name']}: {r.get('detail', '')}")

    if "--no-build" not in sys.argv:
        subprocess.run([sys.executable, os.path.join(ROOT, "generate.py"), "index"], check=True, stdout=subprocess.DEVNULL)
    shots = "--shots" in sys.argv
    if shots:
        os.makedirs(os.path.join(UI, "shots"), exist_ok=True)
    chrome = find_chrome()
    harness = open(os.path.join(UI, "harness.js"), encoding="utf-8").read()
    files = sorted(f for f in glob.glob(os.path.join(UI, "*.js")) if not f.endswith("harness.js"))
    if args:
        unknown = [a for a in args if a not in ("qr", "sw") and not any(a in os.path.basename(f) for f in files)]
        if unknown:   # a misspelled name must not pass by running nothing
            sys.exit(f"ui: no test matches {', '.join(unknown)} (tests are named after tests/ui/*.js)")
        files = [f for f in files if any(a in os.path.basename(f) for a in args)]
    failed = total = 0
    tmp = tempfile.mkdtemp(prefix="bingo-pages-")
    try:
        jobs = []
        for f in files:
            src = open(f, encoding="utf-8").read()
            name = os.path.basename(f)[:-3]
            page = os.path.join(tmp, name + ".html")
            open(page, "w", encoding="utf-8").write(build_page(src, harness))
            url = "file://" + page + header(src, "query", "")
            for size in header(src, "sizes", "1300x757").split():
                w, h = (int(x) for x in size.split("x"))
                jobs.append({"id": len(jobs), "name": name, "size": size, "url": url, "w": w, "h": h,
                             "budget": int(header(src, "budget", "9000")),
                             "shot": os.path.join(UI, "shots", f"{name}-{size}.png") if shots else None})
        if jobs:
            with open(os.path.join(tmp, "jobs.json"), "w") as fh:
                json.dump(jobs, fh)
            par = os.environ.get("UI_PARALLEL") or str(min(6, max(2, (os.cpu_count() or 2))))
            p = subprocess.run(["node", os.path.join(ROOT, "tests", "ui_driver.js"), chrome, os.path.join(tmp, "jobs.json"), par],
                               capture_output=True, text=True, timeout=1800)
            if p.returncode:
                sys.exit("ui: the browser driver failed: " + (p.stderr or p.stdout)[-1500:])
            outs = {r["id"]: r["out"] for r in json.loads(p.stdout)}
            for job in jobs:
                out = outs.get(job["id"])
                res = json.loads(out) if out else [{"name": "page finished the test", "ok": False,
                                                    "detail": "no result (the test crashed or ran out of time)"}]
                report(job["name"], job["size"], res)
                runs += 1
        if not args or any("qr" in a for a in args):
            res = qr_check()
            if res is None:
                print("SKIP  qr (pip install opencv-python-headless to decode QR codes)")
            else:
                report("qr", "node", res)
        if not args or any(a == "sw" for a in args):     # the offline worker, in Node with a fake network
            res = json.loads(subprocess.run(["node", os.path.join(ROOT, "tests", "sw_check.js")],
                                            capture_output=True, text=True, check=True, timeout=60).stdout)
            report("sw", "node", res)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"ui: {total - failed}/{total} checks passed" + (f", {failed} FAILED" if failed else "") +
          f" ({len(files)} tests, {runs} browser runs, {time.time() - t0:.0f}s)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
