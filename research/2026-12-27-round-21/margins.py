"""Exploratory Florence shelf check, performed after grouping. No change to main scores."""
import argparse
from collections import Counter
import json

from readings import HERE, florence, read, simple
from score import as_csv


def compare():
    rows = read("florence_corners")
    leaves = {int(r["index"]): r for r in rows}
    assert sorted(leaves) == list(range(106, 137, 2))
    assert len({r["mask"] for r in rows}) == len(rows) == 16
    records = [["entry", "key", "mark", "body_index", "recto_index", "side",
                "modern", "literal_old", "model_old", "direct", "model"]]
    count = {}
    for name in ("direct", "model"):
        count[name] = dict(compared=0, agrees=0, differences=[])
    for x in florence():
        if x.target is None or simple(x.raw) is None:
            continue
        index = int(x.target)
        k, side = index - index % 2, "rv"[index % 2]
        sheet = leaves[k]
        old, modern = sheet["value"], sheet["arabic"]
        literal = old + side if old else ""
        # This local offset was noticed on the very pages being inspected.
        # It is NOT a rule for the other sections of this volume.
        model = str(int(modern)-1) + side if modern else ""
        out = []
        for name, label in (("direct", literal), ("model", model)):
            if label:
                count[name]["compared"] += 1
                if label == x.raw:
                    count[name]["agrees"] += 1
                else:
                    count[name]["differences"].append(x.ref)
            out.append(int(label == x.raw) if label else "")
        records.append([x.ref, x.key, x.raw, x.target, k, side, modern, literal, model, *out])
    count["rectos"] = len(rows)
    count["roman_read"] = sum(bool(r["value"]) for r in rows)
    count["arabic_read"] = sum(bool(r["arabic"]) for r in rows)
    count["eligible"] = len(records)-1
    count["both_read"] = sum(bool(r["value"] and r["arabic"]) for r in rows)
    count["offsets_when_both_read"] = dict(Counter(
        str(int(r["arabic"])-int(r["value"])) for r in rows if r["value"] and r["arabic"]))
    return count, {"margins.csv": as_csv(records),
                   "margins.json": json.dumps(count, ensure_ascii=False, indent=2) + "\n"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    args = p.parse_args()
    result, files = compare()
    for file, text in files.items():
        path = HERE / file
        if args.write:
            path.write_bytes(text.encode("utf-8"))
        if args.check and path.read_bytes() != text.encode("utf-8"):
            raise SystemExit("Mismatch: " + file)
    print(result)
