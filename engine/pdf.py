"""Print an HTML file to PDF with a headless Chromium-based browser.

Chrome is used because it supports the modern CSS the layouts rely on
(grid, color-mix) and runs the small fit-the-text script before printing.
"""
import os
import shutil
import subprocess

BROWSERS = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def find_browser():
    for b in BROWSERS:
        path = shutil.which(b) or (b if os.path.exists(b) else None)
        if path:
            return path
    return None


def html_to_pdf(html_path, pdf_path):
    browser = find_browser()
    if browser:
        try:   # a stuck Chrome must not hang a build
            # --virtual-time-budget: Chrome prints only once the page has gone quiet, which is after
            # its built-in fonts have loaded and its fit-the-text script has run (it costs no real time).
            subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                            "--virtual-time-budget=20000",
                            f"--print-to-pdf={os.path.abspath(pdf_path)}", os.path.abspath(html_path)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Chrome took over 5 minutes printing {html_path} - close other Chrome windows and try again.")
        return pdf_path
    try:  # fallback: Playwright, if installed (pip install playwright && playwright install chromium)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            page = p.chromium.launch().new_page()
            page.goto("file://" + os.path.abspath(html_path))
            page.wait_for_function("document.documentElement.dataset.fitted === '1'")   # fonts loaded, text fitted
            page.pdf(path=pdf_path, prefer_css_page_size=True, print_background=True)
        return pdf_path
    except ImportError:
        raise RuntimeError("No Chrome/Chromium found and Playwright isn't installed - "
                           "open the .html files in Chrome and use Print > Save as PDF instead.")
