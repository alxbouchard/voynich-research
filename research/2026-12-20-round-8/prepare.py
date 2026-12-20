"""Build only marginal writing profiles, line geometry and editorial edit maps.

No pairwise similarity is evaluated here. No original sequence of words is
saved to the synthetic profile. Use the inventory separately for addresses.
"""
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import sys

from inventory import HASHES, read_lines

HERE = Path(__file__).resolve().parent
RX = re.compile(r"(qo|o)?([ktl][a-z]+)")


def read_raw(directory):
    rows = []
    for filename, digest in HASHES.items():
        source = (directory / filename).read_bytes()
        if hashlib.sha256(source).hexdigest() != digest:
            raise ValueError("Different transcription " + filename)
        raw = source.decode("utf-8-sig")
        starts = {line[1:].split(",")[0] for line in raw.splitlines()
                  if line.startswith("<f") and "<%>" in line}
        data = {}
        for loc, sheet, hand, row in read_lines(raw):
            if loc in data:
                raise ValueError("Duplicate line " + loc)
            data[loc] = (sheet, hand, row, loc in starts)
        rows.append(data)
    return rows


def role(pos, n, paragraph):
    if pos == 0:
        return "p" if paragraph else "a"
    return "e" if pos == n - 1 else "i"


def align(a, b):
    # -2 = missing, -1 = different readable token, >=0 copies a source slot.
    mapping = [-1 if x is not None else -2 for x in b]
    for block in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for j in range(block.size):
            if b[block.b + j] is not None:
                mapping[block.b + j] = block.a + j
    return mapping


def profile(directory):
    a, b = read_raw(directory)
    lex = defaultdict(Counter)
    panel = defaultdict(Counter)
    prefix = defaultdict(Counter)
    layout = []
    for loc, (sheet, hand, words, para) in a.items():
        fol = loc.split(".")[0]
        edits = None
        if loc in b:
            s, h, alt, _ = b[loc]
            if (s, h) != (sheet, hand):
                raise ValueError("Sheet or hand disagreement")
            edits = align(words, alt)
        mask = "".join("1" if w else "0" for w in words)
        layout.append([sheet, hand, loc, int(para), mask, edits])
        for j, w in enumerate(words):
            if w is None:
                continue
            lex[hand + role(j, len(words), para)][w] += 1
            panel[fol][w] += 1
            if j and words[j - 1]:
                m = RX.fullmatch(w)
                if m:
                    for key in ("*", words[j - 1][-1], hand + words[j - 1][-1]):
                        prefix[key][m[1] or "-"] += 1
    if not b.keys() <= a.keys():
        raise ValueError("Unexpected IT-only lines")
    return dict(layout=layout, lex=lex, panel=panel, prefix=prefix)


def render(directory):
    return (json.dumps(profile(directory), ensure_ascii=True, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("ascii")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("python3 -B prepare.py PATH_TO_DATA DESTINATION")
    buf = render(Path(sys.argv[1]))
    Path(sys.argv[2]).write_bytes(buf)
    print(hashlib.sha256(buf).hexdigest())
