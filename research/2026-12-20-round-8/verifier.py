"""Validateur interne du score sur prose simulée, sans relecture humaine indépendante.

Chaque lecture est déjà limitée aux lignes à étudier. Une ligne a pour
adresse le triplet (bifolio, main, identifiant) et contient des mots en
minuscules ASCII. None représente une lacune qui occupe une position.
"""

from collections import defaultdict
from itertools import combinations
from math import fsum
import re


_FORM = re.compile(r"(qo|o)?([ktl][a-z]+)")
_UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")
_EXCLUDED = ("otedy", "qokedy", "qokedy")


def _inventory(reading):
    """Indexe les fenêtres lisibles et marque les adresses ambiguës par None."""
    index = {}
    for sheet, hand, line_id, words in reading:
        address = (sheet, hand, line_id)
        for start in range(len(words) - 4):
            window = words[start:start + 5]
            if None in window:
                continue
            left, a, b, c, right = window
            triple = (a, b, c)
            if triple == _EXCLUDED:
                continue
            key = (triple, address)
            index[key] = None if key in index else (left, right)
    return index


def _units(word):
    match = _FORM.fullmatch(word)
    return _UNIT.findall(match.group(2) if match else word)


def _prefix(x, y):
    first, second = _units(x), _units(y)
    if first == second:
        return 0.0
    for length, (a, b) in enumerate(zip(first, second)):
        if a != b:
            return length / min(len(first), len(second))
    return 1.0


def _difference(flanks1, flanks2):
    l1, r1 = flanks1
    l2, r2 = flanks2
    return _prefix(l1, l2) - _prefix(r1, r2)


def measure(readings):
    """Compte les paires admissibles et renvoie le score de chaque lecture.

    Chaque type a le même poids. Sans paire, les deux scores valent None.
    """
    first, second = readings
    source, other = _inventory(first), _inventory(second)
    groups = defaultdict(list)
    for key, flanks in source.items():
        alternate = other.get(key)
        if flanks is not None and alternate is not None:
            triple, address = key
            groups[triple].append((address, flanks, alternate))

    lines = set()
    pairs = 0
    by_type = [[], []]
    for occurrences in groups.values():
        within = [[], []]
        for first_line, second_line in combinations(occurrences, 2):
            addr1, main1, alt1 = first_line
            addr2, main2, alt2 = second_line
            if addr1[0] == addr2[0]:
                continue
            lines.update((addr1, addr2))
            pairs += 1
            within[0].append(_difference(main1, main2))
            within[1].append(_difference(alt1, alt2))
        if within[0]:
            for means, values in zip(by_type, within):
                means.append(fsum(values) / len(values))

    return {
        "pairs": pairs,
        "types": len(by_type[0]),
        "lines": len(lines),
        "sheets": len({addr[0] for addr in lines}),
        "scores": [fsum(m) / len(m) if m else None for m in by_type],
    }
