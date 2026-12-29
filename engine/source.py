"""The caller page's source: the files in src/, joined in the order src/order.txt gives.

Nothing is changed on the way: the page template is those files as written, top to bottom.
caller.py then fills in the pictures, the game data, the icons and the QR code.
"""
import os

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
ORDER = os.path.join(SRC, "order.txt")


def listed():
    """The entries of src/order.txt, in join order: paths from src/, written with forward slashes."""
    with open(ORDER, encoding="utf-8-sig") as f:      # -sig: some editors put a hidden mark at the start
        lines = [line.strip() for line in f]
    return [line for line in lines if line and not line.startswith("#")]


def read(rel):
    """One listed file's text."""
    path = os.path.join(SRC, *rel.split("/"))
    if not os.path.isfile(path):
        raise SystemExit(f"src/order.txt lists {rel}, which isn't in src/ (add the file, or take its line out)")
    with open(path, encoding="utf-8") as f:
        return f.read()


def join():
    """The whole page template: every listed file, one after another."""
    return "".join(read(rel) for rel in listed())
