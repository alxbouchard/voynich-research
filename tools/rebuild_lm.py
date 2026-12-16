"""Recover the five archived count tables from their exact training strings. No key search."""
import argparse
import json
from pathlib import Path
import re
import sys

import numpy as np

from rebuild_regions import ROOT, require, sha


def render(data, boundary):
    # Phase 2 search_keys.py, phase 4 run_homophonic.py, phase 10 prepare_boundary_lm.py.
    n = 27 if boundary else 26
    require(re.fullmatch(rb"[a-z ]+" if boundary else rb"[a-z]+", data), "Unexpected alphabet")
    a = np.frombuffer(data, dtype=np.uint8).astype(np.int32) - 97
    if boundary:
        a[a == 32 - 97] = 26
    ids = ((a[:-3]*n + a[1:-2])*n + a[2:-1])*n + a[3:]
    counts = np.bincount(ids, minlength=n**4)
    scores = np.log2((counts + .01)/(counts.sum() + .01*n**4))
    return scores.astype("<f8", copy=False).tobytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="new directory, otherwise verify only")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "artifacts/omitted_binary_assets.json").read_bytes())
    entries = {r["path"]: r for r in manifest if r["path"].endswith(".bin")}
    require(len(entries) == 5, "Unexpected binary inventory")
    root = ROOT / "voynich_phase10/data"
    audit = json.loads((root / "boundary_lm_audit.json").read_bytes())
    verified = {}
    for lang in ("italian", "latin"):
        letters = (root / f"{lang}_train.txt").read_bytes()
        words = (root / f"{lang}_train_boundary.txt").read_bytes()
        require(sha(words) == audit[lang]["sha256"] and words.replace(b" ", b"") == letters,
                lang + " training text")
        require((ROOT / "voynich_phase2/data" / f"{lang}_train.txt").read_bytes() == letters, lang)
        for suffix, content in (("", letters), ("_boundary", words)):
            payload = render(content, bool(suffix))
            for n in (2, 10):
                name = f"voynich_phase{n}/data/{lang}_lm{suffix}.bin"
                if name in entries:
                    record = entries[name]
                    require(sha(payload) == record["sha256"] and len(payload) == record["bytes"], name)
                    verified[name] = payload
    require(verified.keys() == entries.keys(), "Missing cache")
    if args.out:
        args.out.mkdir()
        for name, payload in verified.items():
            p = args.out / name
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("xb") as stream:
                stream.write(payload)
    print("Verified 5 caches at 5 paths, 4 distinct contents")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Reconstruction error: {exc}")
