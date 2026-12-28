"""Retrospective diagnostic on archived JPEG frames. No rescoring or replacements."""
import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

from corpus import HERE, check, digest, order, read, write

SESSIONS = ("C", "D")


def frame():
    # No pairing here. Include all 27 double-R images and a book-matched
    # sample of 27 usable images. The drawing, not the subject, is the unit.
    target = {r["subject"] for r in read(HERE / "results/pairs.csv")}
    rows = {r["item"]: r for r in read(HERE / "results/images.csv") if r["subject"] in target}
    roots = [i for i, r in rows.items() if r["A"] == r["B"] == "R"]
    counts = Counter(rows[i]["book"] for i in roots)
    check(counts == {"jac": 19, "nap": 8}, "Wrong double-R population")
    ids = {i: "RR" for i in roots}
    for book, n in sorted(counts.items()):
        pool = [i for i, r in rows.items() if r["usable"] == "1" and r["book"] == book]
        for i in order(pool, "edge-compare-" + book)[:n]:
            ids[i] = "YY"
    check(len(ids) == 54, "Expected 54 drawings")
    return rows, ids, {a: order(ids, "edge-reader-" + a) for a in SESSIONS}


def prepare(folder, dest):
    rows, _, seq = frame()
    for a, keys in seq.items():
        out = dest / a
        out.mkdir(exist_ok=False, parents=True)
        for i, item in enumerate(keys, 1):
            src = folder / (item + ".jpg")
            check(digest(src) == rows[item]["sha256"], "JPEG changed " + item)
            shutil.copyfile(src, out / f"{i:02}.jpg")


def diagnostics(dest):
    pictures, ids, seq = frame()
    ratings = {}
    for a in SESSIONS:
        data = read(HERE / "data" / f"frame_{a}.csv")
        check(len(data) == len(ids), "Length")
        ratings[a] = {}
        for i, (key, row) in enumerate(zip(seq[a], data), 1):
            check(int(row["id"]) == i and row["code"] in {"E", "I", "N", "U"}, "Codes")
            check(len(row["note"].strip()) > 4, "Missing observation")
            ratings[a][key] = row["code"]
    records = []
    for key, group in sorted(ids.items()):
        p = pictures[key]
        records.append([key, p["book"], p["page"], group, *(seq[a].index(key)+1 for a in SESSIONS),
                        *(ratings[a][key] for a in SESSIONS)])
    counts = {}
    for group in ("RR", "YY"):
        for book in ("jac", "nap", "all"):
            codes = [(r[6], r[7]) for r in records if r[3] == group and book in (r[1], "all")]
            counts[group+"_"+book] = dict(n=len(codes), both_edge=codes.count(("E","E")),
                C_edge=sum(c == "E" for c, d in codes),
                D_edge=sum(d == "E" for c, d in codes),
                agreement=sum(c == d for c, d in codes),
                pattern=dict(Counter(c+d for c, d in codes)))
    if dest:
        write(dest / "frames.csv", "item book page stratum C_id D_id C D", records)
        (dest / "frames.json").write_bytes((json.dumps(counts, sort_keys=True, indent=2)+"\n").encode())
    return counts


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--prepare", type=Path, nargs=2, metavar=("JPEG", "NEW_FOLDER"))
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if args.prepare:
        prepare(*args.prepare)
    elif args.write:
        print(diagnostics(HERE / "results"))
    else:
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            diagnostics(Path(tmp))
            for file in Path(tmp).iterdir():
                check(file.read_bytes() == (HERE/"results"/file.name).read_bytes(), file.name)
        print("Frame diagnostics agree.")
