"""R8 synthetic copy benchmark. No third-party imports or executable input.

The input contains hand and location profiles plus a map of gaps and editorial
agreement. It carries no source prose in reading order. The four arms share
the same background and edit map for a given seed. The flanks are not scored
or selected by this module. See METHODS_EN.md for scope and limitations.
"""
from bisect import bisect
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parent
GRAMMAR = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")
PREFIX = re.compile(r"(qo|o)?([ktl][a-z]+)")
FAMILIES = ("first", "independent", "formula", "last")
PROFILE_SHA256 = "b39d613c395aabe2e8edf5b602e39c98f4f4ba08c7febab3cd2990323992a2cf"
DEFAULTS = dict(rate=0.009, use_zl=0.72, local=0.23, pool_reuse=0.14,
                same_hand=0.4, same_sheet=0.18, repeat=0.004)


def random_stream(base_seed, purpose):
    return random.Random("round8." + str(base_seed) + "." + purpose)


class Draw:
    """Fast weighted draw with a stable order."""
    def __init__(self, counts):
        self.words = list(counts)
        self.cum = list(accumulate(counts.values()))
        self.total = self.cum[-1]

    def __call__(self, rng):
        return self.words[bisect(self.cum, rng.random() * self.total)]


def slot(pos, n, para):
    if pos == 0:
        return "p" if para else "a"
    return "e" if pos + 1 == n else "i"


def fit(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PROFILE_SHA256:
        raise ValueError("Check derived profile")
    profile = json.loads(raw)
    lex = {k: Draw(v) for k, v in profile["lex"].items()}
    panel = {k: Draw(v) for k, v in profile["panel"].items()}
    # Fit the continuation law to the 786 most frequent B forms as in V6.
    counts = Counter()
    for freq in profile["lex"].values():
        counts.update(freq)
    chain = defaultdict(Counter)
    for word, count in counts.most_common(786):
        units = ["^", "^"] + GRAMMAR.findall(word) + ["$"]
        for pos in range(2, len(units)):
            chain[tuple(units[pos-2:pos])][units[pos]] += count
    chain = {k: Draw(v) for k, v in chain.items()}
    # Smooth the last-sign rule first to all words, then to each hand.
    prefix = {}
    for key in sorted(profile["prefix"], key=lambda z: (z != "*", len(z), z)):
        observed = profile["prefix"][key]
        prior = {"-": 1, "o": 1, "qo": 1}
        if key != "*":
            parent = prefix["*" if len(key) == 1 else key[-1]]
            prior = {k: 15 * parent[k] for k in prior}
        weights = {k: observed.get(k, 0) + v for k, v in prior.items()}
        prefix[key] = {k: v / sum(weights.values()) for k, v in weights.items()}
    prefix = {k: Draw(v) for k, v in prefix.items()}
    layout = []
    for sheet, hand, loc, para, mask, edits in profile["layout"]:
        inv = {index: j for j, index in enumerate(edits or []) if index >= 0}
        reverse = [inv.get(j, -1) if flag == "1" else -2
                   for j, flag in enumerate(mask)]
        layout.append((sheet, hand, loc, para, mask, edits, reverse,
                       panel[loc.split(".")[0]]))
    return layout, lex, prefix, chain


@lru_cache(maxsize=1)
def fitted():
    return fit(ROOT / "profile.json")


def prefix_choice(word, before, hand, prefix, rng):
    if before and (m := PREFIX.fullmatch(word)):
        final = before[-1]
        draw = prefix.get(hand + final) or prefix.get(final) or prefix["*"]
        pre = draw(rng)
        return ("" if pre == "-" else pre) + m[2]
    return word


def retouch(word, chain, rng):
    """Keep a random strict prefix, regenerate the tail in V6 units."""
    units = GRAMMAR.findall(word)
    for _ in range(8):
        out = units[:rng.randrange(len(units))]
        a, b = (["^", "^"] + out)[-2:]
        while len(out) < 10:
            draw = chain.get((a, b))
            if draw is None:
                break
            unit = draw(rng)
            if unit == "$":
                break
            out.append(unit)
            a, b = b, unit
        variant = "".join(out)
        if variant and variant != word:
            return variant
    return word


def change(source, before, hand, prefix, chain, rng):
    for _ in range(10):
        new = prefix_choice(retouch(source, chain, rng), before, hand, prefix, rng)
        if new != source:
            return new
    return "o" + source


def substrate(seed, settings, layout, lex, prefix):
    rng, side = random_stream(seed, "text"), random_stream(seed, "layout")
    words, orientation = [], []
    for sheet, hand, loc, para, mask, edits, rev, here in layout:
        zl = not edits or side.random() < settings["use_zl"]
        n = len(mask) if zl else len(edits)
        orientation.append(zl)
        row = []
        for j in range(n):
            if 0 < j < n - 1 and rng.random() < settings["local"]:
                token = here(rng)
            else:
                token = lex[hand + slot(j, n, para)](rng)
            token = prefix_choice(token, row[-1] if row else None, hand, prefix, rng)
            if 0 < j < n - 1 and rng.random() < settings["repeat"]:
                token = row[-1]
            row.append(token)
        words.append(row)
    return words, orientation


def schedule(words, layout, seed, settings):
    """Sample a bank of source and reuse slots, without observing their contents.

    A window has four latent words. Neither the visibility of the adjacent
    flanks nor agreement between the two synthetic readings is required.
    """
    rng = random_stream(seed, "schedule")
    slots = [(i, j) for i, w in enumerate(words) for j in range(len(w) - 3)]
    rng.shuffle(slots)
    count = sum(rng.random() < settings["rate"] for _ in slots)
    groups = []
    occupied = set()
    by_hand, by_sheet = defaultdict(list), defaultdict(list)
    for pair in slots:
        sheet, hand = layout[pair[0]][:2]
        by_hand[hand].append(pair)
        by_sheet[sheet].append(pair)

    def reserve(pool, other=None):
        for _ in range(24):
            i, j = rng.choice(pool)
            if other is not None and other[0] == i:
                continue
            if (i, j) not in occupied:
                occupied.update((i, j + k) for k in range(-3, 4))
                return i, j
        return None

    for _ in range(count):
        if groups and rng.random() < settings["pool_reuse"]:
            group = rng.choice(groups)
        else:
            src = reserve(slots)
            if src is None:
                break
            group = [src]
            groups.append(group)
        sheet, hand = layout[group[0][0]][:2]
        z = rng.random()
        if z < settings["same_sheet"]:
            pool = by_sheet[sheet]
        elif z < settings["same_sheet"] + settings["same_hand"]:
            pool = by_hand[hand]
        else:
            pool = slots
        dest = reserve(pool, group[0]) or reserve(slots, group[0])
        if dest is not None:
            group.append(dest)
    return groups


def reuse(words, groups, family, layout, lex, prefix, chain, seed):
    rng = random_stream(seed, "retouch")
    for (i, j), *destinations in groups:
        if not destinations:
            continue
        block = words[i][j:j+4]
        if family == "formula":
            # A three-word entry in a separate repertoire. The host immediately
            # before it was sampled in the background for each occurrence.
            h = layout[i][1]
            phrase = []
            for _ in range(3):
                word = lex[h + "i"](rng)
                phrase.append(prefix_choice(word, phrase[-1] if phrase else None,
                                            h, prefix, rng))
            words[i][j+1:j+4] = phrase
        for t, k in destinations:
            hand = layout[t][1]
            w = words[t]
            if family == "first":
                lead = change(block[0], w[k-1] if k else None, hand, prefix, chain, rng)
                w[k:k+4] = [lead, *block[1:]]
            elif family == "last":
                end = change(block[3], block[2], hand, prefix, chain, rng)
                w[k:k+4] = [*block[:3], end]
            elif family == "independent":
                w[k+1:k+4] = block[1:]
            elif family == "formula":
                w[k+1:k+4] = phrase
            else:
                raise ValueError("unknown family")


def views(seed, layout, words, orientation, lex, prefix):
    a, b = [], []
    rng = random_stream(seed, "editorial")
    for (sheet, hand, loc, para, mask, edits, rev, _), row, zl in zip(layout, words, orientation):
        # One latent line, two editorial projections, never two independent books.
        view1 = [w if known else None for w, known in zip(
            row, (flag == "1" for flag in mask) if zl else (e != -2 for e in edits))]
        view2 = []
        mapping = edits if zl else rev
        if mapping is not None:
            for j, v in enumerate(mapping):
                if v == -2:
                    w = None
                elif v == -1:
                    w = lex[hand + slot(j, len(mapping), para)](rng)
                    w = prefix_choice(w, view2[-1] if view2 else None, hand, prefix, rng)
                else:
                    w = row[v]
                view2.append(w)
        a.append([sheet, hand, loc, view1 if zl else view2])
        if edits is not None:
            b.append([sheet, hand, loc, view2 if zl else view1])
    return a, b


def make(seed, mechanism, settings, trained):
    if mechanism not in FAMILIES:
        raise ValueError("unknown mechanism")
    layout, lex, prefix, chain = trained
    words, orientation = substrate(seed, settings, layout, lex, prefix)
    groups = schedule(words, layout, seed, settings)
    reuse(words, groups, mechanism, layout, lex, prefix, chain, seed)
    return views(seed, layout, words, orientation, lex, prefix)


def generate(base_seed, mechanism):
    return make(base_seed, mechanism, DEFAULTS, fitted())
