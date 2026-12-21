"""Run offline checks. No remote content is loaded as code or followed as instructions."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def table(name, size):
    with (HERE / (name + ".csv")).open(encoding="utf8", newline="") as fh:
        data = list(csv.DictReader(fh))
    check(len(data) == size and all(None not in r and None not in r.values() for r in data),
          f"{name}: count or width")
    return data


def hash_file(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(*args):
    print("+", *args, flush=True)
    subprocess.run([sys.executable, "-B", *args], cwd=HERE, check=True)


def evidence(path):
    rows = table("sources", 644)
    names = {r["file"] for r in rows}
    check(len(names) == len(rows) == len({r["url"] for r in rows}), "source collision")
    check(len({r["sha256"] for r in rows}) == 637, "source digests")
    check(sum(n.startswith("tiles/") for n in names) == 241, "Prague tile count")
    check(sum(n.endswith(".tif") for n in names) == 88, "Antwerp TIFF count")
    check(sum(int(r["bytes"]) for r in rows) == 6818980480, "total byte count")
    for row in rows:
        n, url = row["file"], urlsplit(row["url"])
        check(re.fullmatch(r"[A-Za-z0-9_./-]+", n) and ".." not in n
              and not n.startswith("/") and url.scheme == "https" and url.hostname
              and not url.username and not url.password and int(row["bytes"]) > 0
              and re.fullmatch("[a-f0-9]{64}", row["sha256"]), n)
        if path:
            p = path / n
            check(path in p.resolve().parents and p.is_file() and p.stat().st_size == int(row["bytes"])
                  and hash_file(p) == row["sha256"], "file mismatch: " + n)
    if path:
        print("All source files match by length and SHA-256.")
        pages = json.loads((path / "on81x.json").read_text(encoding="utf8"))["items"]
        for row in rows:
            m = re.fullmatch(r"on81c(\d+)-(\d+)\.jpg", row["file"])
            if m:
                info = pages[int(m[1])-1]["items"][0]["items"][0]["body"]
                check(info["id"].replace("/max/", "/" + m[2] + ",/") == row["url"],
                      "Vienna canvas mismatch")
    else:
        print("644 file references, 637 digests. Sources not loaded.")


def tables():
    a = table("anvers", 17)
    b = table("anvers_reponses", 6)
    check({x["date"] for x in b} - {x["docket"] for x in a} == {"1638-05-07"}, "reply anomaly")
    check(len({x["printed_number"] for x in table("ordres1673", 183)}) == 99, "entry count")
    check([(x["date"], x["stage"]) for x in table("ordres1673", 183)
           if x["printed_number"] == "7215"] ==
          [("1673-05-22", "T"), ("1673-05-22", "M"), ("1673-05-27", "S"),
           ("1673-09-23", "D"), ("1673-09-23", "P")], "preserve anomaly 7215")
    check(len({(x["exposure"], x["mark"]) for x in table("reperes", 21)}) == 21, "centres")
    check(set(Counter((x["exposure"], x["axis"]) for x in table("plis", 378)).values())
          == {21}, "samples per crease")
    check(Counter(r["area"] for r in table("planche", 1038)) ==
          Counter(bodyA=669, bodyB=294, salL=20, salR=39, foot=16), "plate regions")
    rows = table("contact", 192)
    for exposure, rank in (("q0009", 5), ("q0047", 1), ("yale-rf", 5)):
        block = [r for r in rows if r["exposure"] == exposure and float(r["radius_mm"]) == 5]
        check(len({(r["transform"], r["deg"]) for r in block}) == 16, "orientations")
        target, = [r for r in block if r["transform"] == "reflect" and float(r["deg"]) == 0]
        for mode, expected in (("fixed", 1), ("minimum", rank)):
            check(1 + sum(float(r[mode]) < float(target[mode]) for r in block) == expected,
                  f"rank {mode} {exposure}")
    paper = table("papier", 293)
    aggregate = {(r["exposure"], r["area"]): r for r in paper if r["window_0_for_all"] == "0"}
    for key in ("q0047", "q0051", "q0078", "q0081"):
        edge, centre = (aggregate[key, a] for a in ("corner", "body"))
        check(edge["resolved"] == centre["resolved"] == "1" and
              float(edge["peak_lpcm"]) < float(centre["peak_lpcm"]), "paper comparison")
    check(aggregate["yale-paste", "frontSide"]["resolved"] == "0", "front")
    far = [r for r in table("continuite", 105) if r["control"] == "far"]
    check(len(far) == 12 and all(r["ok"] == "0" for r in far), "feasibility stop")
    print("Filed observations and controls cross-checked.")
    for name in ("folds", "layers", "rome", "anvers"):
        run(name + ".py")


def rebuild(path):
    # A separate empty destination avoids overwriting any archived table.
    with TemporaryDirectory(prefix="marci-replay-") as tmp:
        out = Path(tmp)
        run("anvers.py", "--images", path)
        for pdf, prefix in (("557-353", "baresch"), ("557-127", "557-127"), ("568-141", "568-141")):
            subprocess.run(["pdfimages", "-j", path / ("apug" + pdf + ".pdf"),
                            out / ("rome-" + prefix)], check=True)
        run("ordres.py", path / "bish-cat.pdf", out / "ordres1673.csv")
        run("rome.py", "--images", out, "--out", out / "rome.csv")
        run("folds.py", "--images", path, "--trace", out / "plis.csv")
        for script, data in (("contact", "contact"), ("paper", "papier"),
                             ("continuity", "continuite"), ("plate", "planche")):
            run(script + ".py", "--images", path, "--save", out / (data + ".csv"))
        names = ("ordres1673", "rome", "plis", "contact", "papier", "continuite", "planche")
        failed = [n for n in names if hash_file(out / (n + ".csv")) != hash_file(HERE / (n + ".csv"))]
        check(not failed, "not byte identical (check versions before interpretation): " + str(failed))
        print("All seven derived tables match exactly.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshots", type=Path, help="Check all saved raw sources against sources.csv")
    ap.add_argument("--replay", action="store_true", help="Also rebuild the seven extracted tables")
    args = ap.parse_args()
    if args.replay and not args.snapshots:
        ap.error("--replay requires --snapshots")
    if not __debug__:
        ap.error("Disable Python optimization so all assertions run")
    source = args.snapshots.resolve() if args.snapshots else None
    tables()
    evidence(source)
    if args.replay:
        rebuild(source)


if __name__ == "__main__":
    main()
