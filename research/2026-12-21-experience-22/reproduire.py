"""Rebuild the December 2026 exposure inventory from local bibliographic metadata."""

import argparse
from collections import Counter, defaultdict
import csv
import io
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
ID = r"b[123]\.[1-6]\.[0-9]{3}"
HEADER = (
    "id", "ligne_decembre", "code", "classe", "nb_passages_dic", "fiche_cribs",
    "by_hand", "archive_junk", "cite_mai", "plage_mai", "extrait_novembre",
    "ajout_depuis_fevrier", "admissible",
)


def lines(path):
    values = path.read_text(encoding="utf-8").splitlines()
    if not values or len(set(values)) != len(values):
        raise ValueError(f"{path.name}: empty file or duplicate line")
    return values


def read_index(path):
    codes = {}
    sheets, hand, archive = set(), set(), set()
    variants = defaultdict(set)
    for name in lines(path):
        if match := re.fullmatch(rf"bencao/clean/wh/([A-Z]{{4}})-({ID})\.utf", name):
            code, entry = match.groups()
            if entry in codes or code in codes.values():
                raise ValueError(f"Ambiguous code or entry: {name}")
            codes[entry] = code
        elif match := re.fullmatch(r"cribs/([A-Z]{4})(?:-new)?\.cribs", name):
            sheets.add(match[1])
        elif match := re.fullmatch(rf"by-hand/(JUNK/)?({ID})(?:-[0-9]+)?\.txt", name):
            (archive if match[1] else hand).add(match[2])
        elif match := re.fullmatch(r"dics/([A-Z]{4})_(f[0-9]+[rv]\.[0-9]+)_([0-4])\.dic", name):
            variants[match[1], match[2]].add(match[3])
        else:
            raise ValueError(f"Unrecognized index entry: {name}")

    passages = Counter()
    for (code, locus), copies in variants.items():
        if copies != set("01234"):
            raise ValueError(f"Incomplete variant set: {code} {locus}")
        passages[code] += 1
    return codes, sheets, hand, archive, passages


def render(inputs):
    registry = {}
    for line in lines(inputs / "registre.txt"):
        number, entry = line.split()
        if not re.fullmatch(ID, entry) or entry in registry or int(number) < 1:
            raise ValueError(f"Invalid or duplicate registry entry: {line}")
        registry[entry] = int(number)

    february = set(lines(inputs / "fevrier.txt"))
    notes = json.loads((inputs / "mentions.json").read_text(encoding="utf-8"))
    may, november = set(notes["mai"]), set(notes["novembre"])
    revisions = set(notes["revision"])
    start, end = notes["plage_mai"]
    codes, sheets, hand, archive, passages = read_index(inputs / "index.txt")
    ids = february | may | revisions | {start, end} | set(codes) | hand | archive
    unknown = (ids - registry.keys()) | ((sheets | november | set(passages)) - set(codes.values()))
    if unknown or end < start:
        raise ValueError(f"Check May range or unresolved references: {sorted(unknown)}")

    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    for entry, number in sorted(registry.items()):
        code = codes.get(entry, "")
        in_range = start <= entry <= end
        evidence = (
            ("couple", passages[code]),
            ("repere", code in sheets),
            ("extrait", code),
            ("ancien", entry in hand or entry in archive),
            ("cite", entry in may),
            ("plage", in_range),
            ("revision", entry in revisions),
        )
        category = next((name for name, present in evidence if present), "inconnu")
        flags = (code in sheets, entry in hand, entry in archive, entry in may,
                 in_range, code in november, entry not in february)
        # Missing public evidence cannot certify an untouched entry.
        writer.writerow([entry, number, code, category, passages[code], *map(int, flags), 0])
    return output.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare bytes with NOTICES.csv")
    args = parser.parse_args()
    try:
        data = render(HERE / "inputs")
        if args.check:
            if data != (HERE / "NOTICES.csv").read_bytes():
                raise ValueError("NOTICES.csv differs from the reconstructed inventory")
            print(f"OK: {len(data.splitlines()) - 1} entries, byte-identical to NOTICES.csv")
        else:
            sys.stdout.buffer.write(data)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
