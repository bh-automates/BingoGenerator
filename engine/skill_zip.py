"""The picture-bingo-generator skill as a zip, ready to upload in Claude."""
import io
import os
import zipfile

from .built_files import put
from .theme import ROOT


def build_skill_zip():
    """skill/picture-bingo-generator.zip - ready to upload in Claude (Customize > Skills > Upload a skill).
    The zip holds the skill folder at its root, as Claude expects."""
    src = os.path.join(ROOT, "skill", "picture-bingo-generator")
    if not os.path.isdir(src):
        return
    out = os.path.join(ROOT, "skill", "picture-bingo-generator.zip")
    # Stored (not compressed) with a fixed date, so the same skill text gives the same zip on any
    # computer and any day: compressed bytes differ between zlib versions.
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for base, dirs, files in os.walk(src):
            dirs.sort()
            for fn in sorted(files):
                full = os.path.join(base, fn)
                info = zipfile.ZipInfo(os.path.relpath(full, os.path.dirname(src)).replace(os.sep, "/"), (1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.create_system = 3      # the same bytes whichever system builds it
                with open(full, "rb") as f:
                    z.writestr(info, f.read())
    put(out, buf.getvalue())
    print("skill  -> skill/picture-bingo-generator.zip")
