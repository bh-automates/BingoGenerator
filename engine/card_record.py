"""The record of a saved set's printed cards (cards.json)."""
import json
import os

from .built_files import ROOT

# ------------------------------------------------------------------ the record of printed cards
# One row is one printed card: its 25 squares, left to right and top to bottom (null = FREE).
# cards.json is written when a set is saved and is the record of what was printed: nothing in a
# rebuild changes it (only `build --save-as NAME --force` replaces a set on purpose). game.json and
# caller.html are built files, made again from settings.json on every `index`, and every rebuild's
# cards must equal the record.
CARDS_FILE = "cards.json"
CARDS_ABOUT = ("This set's cards exactly as printed: one row per card, 25 squares left to right and top to "
               "bottom, null = FREE. Never edit it: every rebuild is checked against it.")


def cards_record(cards):
    """The text of a set's cards.json (one card per line, so a changed card shows up as one changed line)."""
    rows = ",\n".join("  " + json.dumps(card, ensure_ascii=False) for card in cards)
    return '{\n "about": %s,\n "cards": [\n%s\n ]\n}\n' % (json.dumps(CARDS_ABOUT), rows)


def printed_cards(folder):
    """A saved set's printed cards: from cards.json, or (a set saved before cards.json existed) from
    the game.json that was saved with it. Stops if the set has neither, or one with no card list:
    a rebuild must never invent the record of what was printed."""
    where = os.path.relpath(folder, ROOT)
    for name in (CARDS_FILE, "game.json"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                cards = json.load(f).get("cards")
            if not (isinstance(cards, list) and cards and all(isinstance(c, list) and len(c) == 25 for c in cards)):
                raise SystemExit(f"{where}: its {name} holds no list of cards, so there is nothing to hold the rebuild to. "
                                 "Nothing was written. Restore the file (git checkout).")
            return cards
    raise SystemExit(f"{where}: it has no {CARDS_FILE}, the record of its printed cards. Nothing was written. "
                     "A saved set gets one from `python3 generate.py build ... --save-as NAME`, with its PDFs.")
