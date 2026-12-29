"""Built files: the one way a built file is written, and the record `status` reads."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # the repo folder

# ------------------------------------------------------------------ built files
# Every file `index` makes goes through put(), so that:
#   * a file whose content hasn't changed is left alone (the same source builds the same files on
#     any day and any computer);
#   * `status` can run the same build without writing, and list what it would change.
DRY = False          # True while `status` runs: compare only, write nothing
WOULD_CHANGE = []    # repo-relative paths whose built content differs from the file on disk
DATE_STAMP = re.compile(r'"updated": "\d{4}-\d\d-\d\d"')


def put(path, data, dated=False):
    """Write a built file only if its content changed. dated=True is for caller pages, which carry
    the day they were built ("library updated ..." in Game Setup): a page that differs from the
    saved one only in that date keeps the saved page, so the date means "last changed"."""
    raw = data.encode("utf-8") if isinstance(data, str) else data
    old = None
    if os.path.isfile(path):
        with open(path, "rb") as f:
            old = f.read()
    if old is not None and dated:
        stamp = DATE_STAMP.search(old.decode("utf-8", "replace"))
        if stamp and DATE_STAMP.sub(stamp.group(0), data, count=1).encode("utf-8") == old:
            return old.decode("utf-8")
    if raw != old:
        WOULD_CHANGE.append(os.path.relpath(path, ROOT))
        if not DRY:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(raw)
    return data
