"""The caller page's source: the files in src/, joined in the order src/order.txt gives.

Nothing is changed on the way: the page template is those files as written, top to bottom.
caller.py then fills in the pictures, the game data, the icons and the QR code.
"""
import os

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
ORDER = os.path.join(SRC, "order.txt")


def listed():
    """The entries of src/order.txt, in join order: paths from src/, written with forward slashes."""
    with open(ORDER, encoding="utf-8") as f:
        lines = [line.strip() for line in f]
    return [line for line in lines if line and not line.startswith("#")]


def read(rel):
    """One listed file's text."""
    with open(os.path.join(SRC, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def join(still_here=None):
    """The whole page template: every listed file, one after another.
    still_here: the blocks caller.py still holds while the move to src/ is under way; the list
    names them as @rest-1, @rest-2 ..."""
    return "".join(still_here[rel[1:]] if rel.startswith("@") else read(rel) for rel in listed())
