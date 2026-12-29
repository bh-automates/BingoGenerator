"""Where a caller page came from and which app version it runs (Game Setup's Source line)."""
import datetime
import hashlib
import json
import os
import re
import subprocess

from .built_files import ROOT
from .caller import TEMPLATE


def repo_source():
    """Where the games come from, shown in the caller's Source line: bingo.json's "repo"
    (or else the git remote, as a web link) + today's date."""
    repo = None
    cfg_path = os.path.join(ROOT, "bingo.json")
    if os.path.isfile(cfg_path):
        with open(cfg_path) as f:
            repo = json.load(f).get("repo")
        if repo:
            return {"repo": repo.rstrip("/"), "updated": datetime.date.today().isoformat(), "app": app_version()}
    try:
        url = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
        m = re.search(r"github\.com[:/]+([^/]+)/([^/.\s]+)", url)
        if m:
            repo = f"https://github.com/{m.group(1)}/{m.group(2)}"
    except Exception:
        pass
    return {"repo": repo, "updated": datetime.date.today().isoformat(), "app": app_version()}


def app_version():
    """A short id for the caller app's code (engine/caller.py, engine/qr.js and the page source in
    src/, joined in src/order.txt's order): it changes only when the app changes, so the Source
    line shows which version a page is running."""
    h = hashlib.sha1()
    for name in ("caller.py", "qr.js"):
        with open(os.path.join(ROOT, "engine", name), "rb") as f:
            h.update(f.read())
    h.update(TEMPLATE.encode("utf-8"))    # the joined page: how src/ is cut into files doesn't matter
    return h.hexdigest()[:7]
