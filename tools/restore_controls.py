#!/usr/bin/env python3
"""Recreate the exposed P29 text fixtures, with locked comparisons to the P29 freeze.

This is archive restoration, not decryption, model selection or new calibration.
Python 3.9+, standard library only. No network, no study script imports.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import string
import sys

ROOT = Path(__file__).resolve().parents[1]
P29 = ROOT / "voynich_phase29"
SOURCE = P29 / "sources"


def matches(blob, expected, label):
    if hashlib.sha256(blob).hexdigest() != expected:
        raise ValueError("Digest mismatch: " + label)
    return blob


def prior_notice():
    """Undo three publication link substitutions and require the earlier digest."""
    notice = (ROOT / "voynich_phase28/NOTICE.md").read_text(encoding="utf-8")
    changes = {
        "c51c8e5c49c018": "sources/PERSEUS_README.md",
        "05d7854d6fc29c": "sources/manzoni.txt",
        "d7c40d83e7f191": "sources/PROVENANCE.json",
    }
    for anchor, original in changes.items():
        ref = "../docs/PIECES_REFERENCES.md#piece-" + anchor
        if notice.count(ref) != 1:
            raise ValueError("Historical notice changed")
        notice = notice.replace(ref, original)
    return notice.encode("utf-8")


def restore():
    files = json.loads((P29 / "FREEZE.json").read_bytes())["files"]
    inputs = {}
    for lang in ("latin", "italian"):
        path = ROOT / ("voynich_phase10/data/" + lang + "_train_boundary.txt")
        inputs[lang] = matches(path.read_bytes(), files["references/" + lang + ".txt"], lang).decode("ascii").split()
    book = ROOT / "voynich_phase28/data/source_texts/latin.txt"
    text = matches(book.read_bytes(), files["sources/prepared/latin.txt"], book.name).decode("ascii").split()
    output = {"PHASE28_NOTICE.md": prior_notice()}

    # P28 protocol, known windows and exposed challenge cases. Selection of
    # exact serialization was guided by the archived digests. No solver here.
    for case, lang, base in (("c012", "latin", 2), ("c013", "latin", 2),
                             ("c017", "latin", 5), ("c035", "italian", 5)):
        number = 0 if lang == "latin" else 1
        if base == 2:
            offset = 4000 * base
            parts = text[offset:offset + 1000], text[offset + 1100:offset + 1500]
        else:
            pool = sorted({w for w in inputs[lang] if len(w) > 1 and w.endswith("a") and w.count("a") == 1})
            sample = random.Random(283000 + number).choices(pool, k=1400)
            parts = sample[:1000], sample[1000:]

        rng = random.Random(280000 + 100 * number + base)
        symbols = list(string.ascii_uppercase + "01")
        rng.shuffle(symbols)
        marked = set(rng.sample(string.ascii_lowercase, 12)) if base == 2 else set()
        cipher = {c: symbols[i] + (symbols[27] if c in marked else "")
                  for i, c in enumerate(string.ascii_lowercase)}
        ending = symbols[26] if case == "c013" else ""
        for label, part, count in zip(("fit", "transfer"), parts, (1000, 400)):
            if len(part) != count:
                raise ValueError("Truncated word range")
            encoded = ["".join(cipher[c] for c in word) + ending for word in part]
            for kind, words in (("plain", part), ("cipher", encoded)):
                name = f"regressions/{case}/{kind}_{label}.txt"
                output[name] = (" ".join(words) + "\n").encode("ascii")
    expected = {p.removeprefix("sources/") for p in files
                if re.fullmatch(r"sources/(?:regressions/c[0-9]+/[a-z_]+\.txt|PHASE28_NOTICE\.md)", p)}
    if set(output) != expected or len(output) != 17:
        raise ValueError("P29 inventory changed")
    for p, data in output.items():
        matches(data, files["sources/" + p], p)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="optional new folder outside the repository")
    args = parser.parse_args()
    austen = "voynich_phase24/sources/austen_1342.txt"
    frozen = json.loads((ROOT / "voynich_phase24/FREEZE.json").read_bytes())["files"]
    matches((ROOT / austen).read_bytes(), frozen[austen], austen)
    content = restore()
    if args.out:
        if args.out.resolve().is_relative_to(ROOT):
            raise ValueError("Choose a new folder outside the checkout")
        args.out.mkdir()
    for p, data in content.items():
        if args.out:
            target = args.out / p
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as f:
                f.write(data)
        elif (SOURCE / p).read_bytes() != data:
            raise ValueError("P29 copy differs: " + p)
    print("OK P24 Austen and P29 notice plus 16 known control files. Four truth.json files remain unavailable.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Stopped: {exc}")
