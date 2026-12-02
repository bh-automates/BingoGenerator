"""The game logic: which pictures go under which letter, and what's on each card.

Two steps:
1. plan_columns() - split the icon pool into 5 columns (B, I, N, G, O) of
   `per_letter` pictures each. Optional rules:
     fix_letters: a picture whose name starts with a column's letter goes in
                  that column ("Bells" -> B). If a letter has more matches than
                  fit, the extras are picked at random to go back into the pool.
     alpha:       fill the remaining slots in A-Z order, left to right (B column
                  gets the earliest names, O the latest), then sort each column A-Z.
                  When off, the pool is shuffled and columns keep that random order.
   A preset can instead set categories per column (theme.json "categories"); then
   category_columns() takes the first `per_letter` of each category, in listed order,
   and the rules above don't apply.
2. make_cards() - each card picks 5 pictures from each column at random
   (4 from N when there's a FREE space). Cards are checked so no two match.
"""
import random
from math import ceil, comb, log

LETTERS = "BINGO"


# Printed cards must never change, but Python only promises that random() repeats across versions;
# shuffle() and sample() may change. These are frozen copies of CPython 3.9-3.13's algorithms, built
# on getrandbits() (the Mersenne Twister, unchanged for decades). check_library proves every saved set
# still rebuilds to exactly its printed cards.
def _below(rng, n):
    """A random int in [0, n), as random.Random._randbelow_with_getrandbits."""
    if not n:
        return 0
    k = n.bit_length()
    r = rng.getrandbits(k)
    while r >= n:
        r = rng.getrandbits(k)
    return r


def _shuffle(rng, x):
    """As random.Random.shuffle(x)."""
    for i in reversed(range(1, len(x))):
        j = _below(rng, i + 1)
        x[i], x[j] = x[j], x[i]


def _sample(rng, population, k):
    """As random.Random.sample(population, k)."""
    n = len(population)
    if not 0 <= k <= n:
        raise ValueError("Sample larger than population or is negative")
    result = [None] * k
    setsize = 21
    if k > 5:
        setsize += 4 ** ceil(log(k * 3, 4))
    if n <= setsize:
        pool = list(population)
        for i in range(k):
            j = _below(rng, n - i)
            result[i] = pool[j]
            pool[j] = pool[n - i - 1]
    else:
        selected = set()
        for i in range(k):
            j = _below(rng, n)
            while j in selected:
                j = _below(rng, n)
            selected.add(j)
            result[i] = population[j]
    return result


def plan_columns(pool, per_letter, fix_letters=True, alpha=True, seed=2026):
    need = len(LETTERS) * per_letter
    if len(pool) < need:
        raise ValueError(f"{per_letter} per letter needs {need} icons, but only {len(pool)} are available. "
                         "Draw more icons or lower --per-letter.")
    pool = list(pool[:need])
    rng = random.Random(seed)
    groups = {L: [] for L in LETTERS}
    rest = []
    if fix_letters:
        by_letter = {L: [n for n in pool if n[0].upper() == L] for L in LETTERS}
        for L, matches in by_letter.items():
            if len(matches) > per_letter:          # too many for one column: random ones stay
                _shuffle(rng, matches)
            groups[L] = matches[:per_letter]
        placed = {n for g in groups.values() for n in g}
        rest = [n for n in pool if n not in placed]
    else:
        rest = pool
    if alpha:
        rest = sorted(rest, key=str.lower)
    else:
        _shuffle(rng, rest)
    rest.reverse()                                  # pop() hands them out in order
    for L in LETTERS:
        while len(groups[L]) < per_letter:
            groups[L].append(rest.pop())
    if alpha:
        for L in LETTERS:
            groups[L].sort(key=str.lower)
    return groups


def category_columns(categories, per_letter):
    """Categories per column (Food under B, Animals under I ... or 75-ball numbers: B 1-15,
    I 16-30 ...): each column takes the first `per_letter` pictures of its own category, in
    listed order, so smaller games use the top of each list and a picture keeps its column.
    categories: {"B": {"name": ..., "pictures": [...]}, ...} as Theme.categories() returns."""
    short = [L for L in LETTERS if len(categories.get(L, {}).get("pictures", [])) < per_letter]
    if short:
        raise ValueError(f"{per_letter} per letter needs {per_letter} pictures in every category, "
                         f"but {', '.join(short)} {'has' if len(short) == 1 else 'have'} fewer. "
                         "Add pictures to those categories or lower --per-letter.")
    return {L: list(categories[L]["pictures"][:per_letter]) for L in LETTERS}


def max_cards(groups, free_space=True):
    """How many different cards the columns allow (cards that differ only in order count as the same)."""
    n = 1
    for L in LETTERS:
        n *= comb(len(groups[L]), 4 if (L == "N" and free_space) else 5)
    return n


def make_cards(groups, count, free_space=True, seed=1225):
    most = max_cards(groups, free_space)
    if count > most:
        raise ValueError(f"these columns allow only {most} different cards, and {count} were asked for. "
                         "Raise --per-letter or make fewer cards.")
    rng = random.Random(seed)
    seen, cards, tries = set(), [], 0
    while len(cards) < count:
        tries += 1
        if tries > count * 1000:
            raise ValueError("couldn't make that many different cards - add pictures or make fewer cards")
        cols = {L: _sample(rng, groups[L], 4 if (L == "N" and free_space) else 5) for L in LETTERS}
        key = tuple(tuple(sorted(cols[L])) for L in LETTERS)
        if key not in seen:
            seen.add(key)
            cards.append(cols)
    return cards


def card_rows(cols, free_space=True):
    """Turn a card's columns into 5 rows of 5 cells; None marks the FREE space."""
    rows = []
    for r in range(5):
        row = []
        for L in LETTERS:
            if free_space and L == "N":
                row.append(None if r == 2 else cols[L][r if r < 2 else r - 1])
            else:
                row.append(cols[L][r])
        rows.append(row)
    return rows
