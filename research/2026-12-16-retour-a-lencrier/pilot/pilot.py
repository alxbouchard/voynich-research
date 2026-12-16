"""Offline utilities for the modern quill pilot. Keep keys away from the reader."""
import argparse
import csv
import hashlib
import json
import re
import secrets
import sys
from pathlib import Path

import PIL
import numpy as np

from optics import check, measure, nat, pixels, read_rows

SLOTS = {"dev": ("D1", "D2"), "held": tuple("V"+str(i) for i in range(1, 7))}
GROUPS = tuple(range(0, 16, 4))
VERSION = "quill-1.1"


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"),
                       allow_nan=False, ensure_ascii=True) + "\n").encode()


def digest(obj):
    return hashlib.sha256(encoded(obj)).hexdigest()


def file_hash(path):
    with Path(path).open("rb") as handle:
        h = hashlib.sha256()
        for block in iter(lambda: handle.read(1024*1024), b""):
            h.update(block)
        return h.hexdigest()


def method():
    base = Path(__file__).resolve().parent
    return digest({"version": VERSION, "python": list(sys.version_info[:3]),
                   "Pillow": PIL.__version__, "numpy": np.__version__,
                   "code": {f: file_hash(base/f) for f in ("pilot.py", "optics.py", "METHODS.md")}})


def write_new(path, obj):
    with Path(path).open("xb") as stream:
        Path(path).chmod(0o600)
        stream.write(encoded(obj))
    return file_hash(path)


def read(path, witness_hash=None):
    data = Path(path).read_bytes()
    if witness_hash is not None:
        check(hashlib.sha256(data).hexdigest() == witness_hash, "witness digest mismatch")
    obj = json.loads(data)
    check(encoded(obj) == data, "need the original canonical file")
    return obj


def validate(actions):
    check(len(actions) == 16, "16 events required")
    last = -1
    for i, row in enumerate(actions):
        line, drawn, seen, end, start, dry = row
        check(line == i+1 and type(line) is int, "bad line number")
        check(drawn in ("A", "B", "C", "D") and seen == drawn, "unverified gesture")
        check(type(end) is int and type(start) is int and last < end < start,
              "invalid video times")
        check(type(dry) is int and dry in (0, 1), "dry must be 0 or 1")
        last = start
    for j in GROUPS:
        check({r[1] for r in actions[j:j+4]} == set("ABCD"), "invalid set of slips")


def log_rows(path):
    events = []
    for line, drawn, seen, end, start, dry in read_rows(
            path, "line,drawn,seen,luna_end_ms,nova_start_ms,dry"):
        events.append([nat(line), drawn, seen, nat(end), nat(start), nat(dry)])
    events.sort()
    validate(events)
    return events


def check_meta(meta):
    check(set(meta) == {"version", "slot", "session", "dpi", "rgb", "file", "commit"},
          "unexpected receipt field")
    check(meta["version"] == VERSION, "version mismatch")
    check(re.fullmatch(r"[0-9a-f]{12}", meta["session"]), "expected 12 hex session digits")
    check(type(meta["dpi"]) is int and meta["dpi"] >= 600, "scan below 600 ppi")
    check(all(re.fullmatch(r"[0-9a-f]{64}", meta[k]) for k in ("rgb", "file", "commit")),
          "invalid SHA-256")


def seal(slot, session, dpi, source, movie, log, private, public):
    """Keeper only. Obtain independent eligibility review first."""
    check(slot in SLOTS["dev"]+SLOTS["held"], "unknown writer slot")
    check(Path(movie).stat().st_size > 0, "empty film")
    check(not Path(public).exists() and not Path(private).exists()
          and Path(private).resolve().parent != Path(public).resolve().parent,
          "separate new files for public receipt and private key")
    header = {"version": VERSION, "slot": slot, "session": session, "dpi": dpi,
              "rgb": pixels(source), "file": file_hash(source)}
    key = {"header": header, "nonce": secrets.token_hex(32), "events": log_rows(log),
           "movie": file_hash(movie)}
    receipt = dict(header, commit=digest(key))
    check_meta(receipt)
    write_new(private, key)
    return write_new(public, receipt)


def open_key(key, receipt):
    check_meta(receipt)
    check(receipt == dict(key["header"], commit=digest(key)), "action key does not match receipt")
    check(re.fullmatch(r"[0-9a-f]{64}", key["nonce"]) and
          re.fullmatch(r"[0-9a-f]{64}", key["movie"]), "invalid private record")
    validate(key["events"])
    return key["events"]


def best(scores):
    check(len(scores) == 4 and all(v is None or type(v) is int for v in scores),
          "four integer scores or abstentions required")
    if any(x is None for x in scores):
        return None
    m = max(scores)
    return scores.index(m) if scores.count(m) == 1 else None


def picks(scores):
    winners = []
    for j in GROUPS:
        i = best([r["dark"] for r in scores[j:j+4]])
        winners.append(None if i is None else j+i+1)
    return winners


def page(root, slot, dev):
    receipt = read(root/(slot+".receipt.json"))
    check_meta(receipt)
    check(receipt["slot"] == slot, "wrong receipt")
    filename = root/(slot+".scan")
    coords = root/(slot+".csv")
    check(file_hash(filename) == receipt["file"] and pixels(filename) == receipt["rgb"],
          "scan does not match receipt")
    data = measure(filename, coords, receipt["dpi"], dev)
    return {"receipt": receipt, "boxes_sha256": file_hash(coords), "data": data,
            "picks": picks(data["scores"])}


def unique(receipts):
    for k in ("slot", "session", "file", "rgb", "commit"):
        check(len({r[k] for r in receipts}) == len(receipts), "duplicate "+k)


def passed_before(stage, proof):
    if stage == "dev":
        check(not proof, "unexpected prior result")
        return [], None
    check(proof and len(proof) == 2, "held stage needs witnessed development report")
    report = read(*proof)
    check(report["stage"] == "dev" and report["method"] == method()
          and report["status"] == "dev_pass"
          and set(report["writers"]) == set(SLOTS["dev"])
          and all(x["hits"] >= 3 and x["ink"] >= 19 and x["blank"] >= 19
                  for x in report["writers"].values()), "development gate closed")
    check([x["slot"] for x in report["receipts"]] == list(SLOTS["dev"]), "wrong prior slots")
    for r in report["receipts"]:
        check_meta(r)
    return report["receipts"], proof[1]


def predict(stage, scans, proof=None):
    """No keys here. Do not release held scans until the witness has verified development."""
    earlier, prior_hash = passed_before(stage, proof)
    root = Path(scans)
    expected = {s+suffix for s in SLOTS[stage] for suffix in (".receipt.json", ".scan", ".csv")}
    check(not ({item.name for item in root.iterdir()} - expected - {".DS_Store"}),
          "unexpected files or possible answer disclosure in scan directory")
    pages = {slot: page(root, slot, stage == "dev") for slot in SLOTS[stage]}
    unique(earlier + [p["receipt"] for p in pages.values()])
    return {"stage": stage, "method": method(), "prior": prior_hash, "pages": pages}


def passes_filter(pages):
    return all(len(p["data"][kind]) == 20 and sum(p["data"][kind]) >= 19
               for p in pages.values() for kind in ("ink", "blank"))

def first_three(values, actual):
    if actual == 3:
        return None
    if None in values[:3]:
        return False
    return all(values[actual] > v for i, v in enumerate(values[:3]) if i != actual)


def assess(p, events):
    validate(events)
    data = p["data"]
    scores = data["scores"]
    check(len(scores) == 16 and [r["line"] for r in scores] == list(range(1, 17)),
          "incomplete optical results")
    check(p["picks"] == picks(scores), "predictions changed")
    out = {"hits": 0, "over_pause": 0, "time": 0, "pre": 0, "width": 0,
           "dry_lines": sum(e[-1] for e in events), "abstained_sets": 0, "sets": []}
    for j in GROUPS:
        actions = [e[2] for e in events[j:j+4]]
        actual, pause = actions.index("A"), actions.index("B")
        secs = [e[4]-e[3] for e in events[j:j+4]]
        chunk = scores[j:j+4]
        vals = [r["dark"] for r in chunk]
        missing = None in vals
        hit = best(vals) == actual
        over = not missing and vals[actual] > vals[pause]
        out["hits"] += int(hit)
        out["over_pause"] += int(over)
        out["time"] += int(best(secs) == actual)
        for name in ("width", "pre"):
            out[name] += int(best([r[name] for r in chunk]) == actual)
        out["abstained_sets"] += int(missing)
        out["sets"].append({"set": j//4+1, "hit": hit, "over_pause": over,
                            "dip_line": j+actual+1, "pick": p["picks"][j//4],
                            "missing": missing, "gap_ms": dict(zip(actions, secs)),
                            "first_three_hit": first_three(vals, actual)})
    if "blank" in data:
        out.update({k: sum(data[k]) for k in ("ink", "blank")})
    return out


def decision(stage, writers):
    check(set(writers) == set(SLOTS[stage]), "missing or unexpected writer")
    pages = list(writers.values())
    if stage == "dev":
        return "dev_pass" if all(r["hits"] >= 3 and min(r["ink"], r["blank"]) >= 19
                                 for r in pages) else "stop_dev"
    def meets(field):
        return sum(r[field] >= 3 for r in pages) >= 5

    if not meets("hits") or sum(r["over_pause"] for r in pages) < 19:
        return "stop_held"
    if meets("time"):
        return "timing_confounded"
    return "eligible_for_new_modern_test"


def evaluate(stage, scans, lock, witness, keys, proof=None):
    saved = read(lock, witness)
    check(encoded(saved) == encoded(predict(stage, scans, proof)), "not reproducible from scans")
    pages = saved["pages"]
    if stage == "dev":
        check(passes_filter(pages), "filter failed, stop before keys")
    writers = {}
    movies = set()
    for slot, p in pages.items():
        key = read(Path(keys)/(slot+".key.json"))
        events = open_key(key, p["receipt"])
        check(key["movie"] not in movies, "duplicate film")
        movies.add(key["movie"])
        writers[slot] = assess(p, events)
    totals = {k: sum(w[k] for w in writers.values()) for k in
              ("hits", "over_pause", "pre", "time", "width", "abstained_sets", "dry_lines")}
    totals["writers_ge3"] = {k: sum(w[k] >= 3 for w in writers.values())
                             for k in ("hits", "pre", "time", "width")}
    sets = [s for w in writers.values() for s in w["sets"]]
    totals["dip_on_fourth"] = sum(s["dip_line"] % 4 == 0 for s in sets)
    totals["fourth_hits"] = sum(s["dip_line"] % 4 == 0 and s["hit"] for s in sets)
    totals["first_three_trials"] = sum(s["first_three_hit"] is not None for s in sets)
    totals["first_three_hits"] = sum(s["first_three_hit"] is True for s in sets)
    return {"stage": stage, "method": method(), "predictions": witness, "prior": saved["prior"],
            "receipts": [p["receipt"] for p in pages.values()], "writers": writers, "totals": totals,
            "status": decision(stage, writers)}


def blank_forms(folder):
    path = Path(folder)
    path.mkdir(mode=0o700, parents=False, exist_ok=False)
    for name in ("events", "dev-boxes", "held-boxes"):
        with (path/(name+".csv")).open("x", newline="", encoding="ascii") as fd:
            w = csv.writer(fd, lineterminator="\n")
            if name == "events":
                w.writerow(["line", "drawn", "seen", "luna_end_ms", "nova_start_ms", "dry"])
                for n in range(1, 17):
                    w.writerow([n, "", "", "", "", ""])
            else:
                w.writerow(["kind", "index", "x0", "y0", "x1", "y1"])
                for n in range(1, 17):
                    for k in ("luna", "nova"):
                        w.writerow([k, n, "", "", "", ""])
                if name == "dev-boxes":
                    for n in range(1, 21):
                        for k in ("ink", "blank"):
                            w.writerow([k, n, "", "", "", ""])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    sub.add_parser("forms").add_argument("new_directory")
    k = sub.add_parser("seal", help="keeper only, privately checked session")
    k.add_argument("slot", choices=SLOTS["dev"]+SLOTS["held"])
    k.add_argument("session", help="fresh random 12-hex-digit ID")
    k.add_argument("dpi", type=int)
    for arg in ("scan", "movie", "log", "private_key", "receipt"):
        k.add_argument(arg)
    k.add_argument("--verified", required=True, action="store_true",
                   help="keeper confirms eligibility, consent and complete film review")
    for op in ("lock", "reveal"):
        a = sub.add_parser(op)
        a.add_argument("stage", choices=tuple(SLOTS))
        a.add_argument("scans")
        if op == "reveal":
            for item in ("predictions", "witness_hash", "keys"):
                a.add_argument(item)
        a.add_argument("output")
        a.add_argument("--dev", nargs=2, metavar=("REPORT", "SHA256"))
    args = cli.parse_args()
    if args.command == "forms":
        blank_forms(args.new_directory)
    elif args.command == "seal":
        print("Receipt SHA-256", seal(args.slot, args.session, args.dpi, args.scan, args.movie,
                                     args.log, args.private_key, args.receipt))
    elif args.command == "lock":
        data = predict(args.stage, args.scans, args.dev)
        print("Predictions SHA-256", write_new(args.output, data))
        if args.stage == "dev" and not passes_filter(data["pages"]):
            cli.exit(3, "Filter failed. Stop without releasing keys or held material.\n")
        print("Have the witness keep the digest and the file before any key release.")
    else:
        report = evaluate(args.stage, args.scans, args.predictions, args.witness_hash,
                          args.keys, args.dev)
        print("Report SHA-256", write_new(args.output, report))
        print(report["status"])
        print(json.dumps(report["totals"], sort_keys=True))
        if report["status"] in ("stop_held", "stop_dev", "timing_confounded"):
            raise SystemExit(3)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, csv.Error) as exc:
        raise SystemExit(f"Stopped without a decision: {exc}") from exc
