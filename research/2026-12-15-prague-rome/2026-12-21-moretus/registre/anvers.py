"""Verify Antwerp date groups, finding aids and optional local IIIF sources.

The hand readings in the CSVs are observations. No OCR, network, or inference of
the date of a delivery. Use the proleptic Gregorian calendar for all dates here.
"""
import argparse
import csv
from collections import Counter
from datetime import date, timedelta
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def records(path):
    with (HERE / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def events(rows):
    return [date.fromisoformat(x["letter_date"]) for x in rows]


def interval(row, name):
    return range(int(row["first_" + name]), int(row["last_" + name]) + 1)


def check_archives(folder, rows, outgoing):
    def manifest(file):
        return json.loads((folder / file).read_text(encoding="utf8"))

    whole = manifest("ant-inv.json")["sequences"][0]["canvases"]
    copies = manifest("ant-146.json")["sequences"][0]["canvases"]
    check((len(whole), len(copies)) == (748, 247), "manifest lengths")
    for row in rows:
        uid = row["museum_id"]
        page = (folder / f"a{uid}.html").read_text(encoding="utf8")
        sub = manifest(f"ant-m{uid}.json")
        check(row["letter_date"] in page and row["manifest"] in page, uid)
        check("Theodoor Moerentorf" in page and "Balthasar I Moretus" in page, uid)
        check("p. " + row["first_page"] + "-" + row["last_page"] in page, uid)
        check(row["manifest"] == sub["@id"], uid)
        items = sub["sequences"][0]["canvases"]
        nums = interval(row, "canvas")
        check(len(items) == len(nums), uid)
        for m, k in zip(items, nums):
            for key in ("label", "rendering", "thumbnail"):
                check(m[key] == whole[k - 1][key], f"{uid} canvas {k} {key}")
    for row in outgoing:
        for n in range(int(row["start_canvas"]), int(row["end_canvas"]) + 1):
            check(copies[n - 1]["label"] == f"MPM_AR-PN-0146_{n:05d}.tif", str(n))
    print("50 items matched by file label, rendering and thumbnail, 2 volumes, 17 manifests")


def audit(folder=None):
    rows = records("anvers.csv")
    outgoing = records("anvers_reponses.csv")
    check([int(x["museum_id"]) for x in rows] == list(range(1077, 1094)), "letters")
    for name, lo in [("page", 705), ("canvas", 661)]:
        check([n for x in rows for n in interval(x, name)] == list(range(lo, lo+50)), name)
    check(all(len(interval(x, "page")) == len(interval(x, "canvas")) for x in rows), "runs")
    check(Counter(x["role"] for x in rows) ==
          {"context": 5, "discovery": 4, "forecast": 4, "month_only": 4}, "strata")
    hiko = records("../hiko.csv")
    answers = sorted(x["computed_date"] for x in hiko if "Arch. 146" in x["shelfmark"]
                     and x["sender"].startswith("Moretus, Balthasar")
                     and x["recipient"] == "Moretus, Theodor")
    check(answers == [x["date"] for x in outgoing], "6 copies in HIKO")
    index = [int(x["start_page"]) for x in outgoing]
    check(index == [286, 321, 334, 349, 354, 373], "index view 4")
    for row in outgoing:
        for key in ("start", "end"):
            check(int(row[key+"_page"]) // 2 + 6 == int(row[key+"_canvas"]), "copybook")
    incoming = {x["computed_date"]: x["shelfmark"] for x in hiko
                if x["sender"] == "Moretus, Theodor" and x["recipient"].startswith("Moretus, Balthasar")
                and "Arch. 89" in x["shelfmark"] and x["computed_date"] < "1640"}
    check(set(incoming) == {x["letter_date"] for x in rows[3:]}, "14 dates")
    discrepancies = []
    for row in rows[3:]:
        nums = re.findall(r"\d+", incoming[row["letter_date"]])
        if nums[-2:] != [row["first_page"], row["last_page"]]:
            discrepancies.append(row["museum_id"])
    check(discrepancies == ["1085"], "page ranges")
    dated, months = Counter(), Counter()
    forecasts = []
    for r in rows:
        stamp = r["docket"]
        if len(stamp) == 7:
            date.fromisoformat(stamp + "-01")
            months[stamp] += 1
            continue
        check(stamp in answers and stamp > r["letter_date"], "docket date")
        dated[stamp] += 1
        if r["role"] == "forecast":
            predicted = next(t for t in answers if t > r["letter_date"])
            forecasts.append((r["museum_id"], predicted, stamp))
    check(sum(dated.values()) == 13 and len(dated) == 5, "docket groups")
    check(months == {"1638-10": 2, "1639-09": 2}, "month-only groups")
    errors = [uid for uid, p, obs in forecasts if p != obs]
    check(errors == ["1086"] and len(forecasts) == 4, "forecast comparison")
    days = events(rows)
    candidate = days[6] + timedelta(days=8)
    check(candidate.isoformat() == "1637-12-05" and candidate.weekday() == 5, "candidate")
    check(Counter(t.weekday() for t in days) == {5: 14, 4: 2, 3: 1}, "weekday counts")
    moret = [x["date"] for x in records("../emlo.csv") if x["from"] == "Moret"
             and x["to"] == "Kircher" and x["date"] < "1640"]
    check(moret == ["1638-12-25", "1639-01-08"], "EMLO January")
    chain = [date.fromisoformat(t) for t in moret] + [
        days[-2]-timedelta(days=14), days[-2], date(1639, 2, 19)]
    check(all((b-a).days == 14 for a, b in zip(chain, chain[1:])), "composite sequence")
    print("Coverage: 17 letters, 50 pages, 6 outgoing records")
    print("Exact dates, month-only:", dict(dated), dict(months))
    print("ID / first later entry / docket:", forecasts)
    print("Saturdays:", sum(d.weekday() == 5 for d in days), "of", len(rows))
    print("Mixed evidence (3 is inferred, 5 is a notebook reference):", *chain)
    if folder is not None:
        check_archives(folder, rows, outgoing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, help="directory of original notices and manifests")
    audit(parser.parse_args().images)
