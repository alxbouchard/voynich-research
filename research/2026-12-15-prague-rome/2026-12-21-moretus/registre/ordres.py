"""Internal cross-check of a printed 2014 historical catalogue, pp. 210–650."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree

SHA = "37d9370a1c4908216a3bbd56e517a62e48a98025aac944fa1f5fd831b48caed8"
MONTH = "ian feb mar apr mai iun iul aug sep oct nov dec".split()
STAGES = "TMSDP"
# Jujeczka, Gerlic & Könighaus, 2014. Table II, p. 193, left column a–e.
EXPECTED = {
    "02-25": (10, 10, 10, 7, 5),
    "03-18": (2, 2, 3, 5, 3),
    "04-01": (0, 0, 3, 3, 6),
    "04-03": (0, 0, 0, 1, 0),
    "04-04": (0, 0, 0, 0, 1),
    "05-14": (1, 1, 0, 0, 0),
    "05-22": (2, 2, 0, 0, 0),
    "05-27": (7, 7, 9, 4, 6),
    "09-23": (4, 4, 16, 13, 7),
    "10-01": (0, 0, 1, 1, 2),
    "10-28": (0, 0, 0, 0, 1),
    "12-17": (0, 0, 0, 0, 0),  # one abbatial blessing in f
    "12-23": (2, 2, 5, 6, 8),
    "12-26": (0, 0, 0, 0, 1),
}


def rows(pages):
    for page_no, page in enumerate(pages, 210):
        columns = [[], []]
        for word in page.findall("./{*}word"):
            x, y = map(float, (word.get("xMin"), word.get("yMin")))
            if 45 < y < 666:
                columns[int(x > 250)].append((y, x, word.text or ""))
        for col, words in enumerate(columns):
            last = None
            for y, x, text in sorted(words):
                if last is None or y - last > 2:
                    if last is not None:
                        yield page_no, col, sorted(line)
                    last, line = y, []
                line.append((x, text))
            if last is not None:
                yield page_no, col, sorted(line)


def records(pages):
    entry = None
    for page_no, col, line in rows(pages):
        x, word = line[0]
        if (page_no,word) != (469,"1806") and abs(x - (255.45 if col else 56.7)) < 1.5 and re.fullmatch(r"\d{1,5}", word):
            if entry is not None:
                yield (*entry, " ".join(body))
            entry = (page_no, col, int(word))
            body = []
            line = line[1:]
        if entry is not None:
            body.append(" ".join(txt for _, txt in line))
    if entry is not None:
        yield (*entry, " ".join(body))


def stages(body):
    # Baseline of an italic title was sorted after the first two words of its line.
    body = body.replace("S 27 frater: mai. 1673", "frater: S 27 mai. 1673")
    pattern = r"(?<![a-zA-Z])(TM|T|M|S|D|P)\s*(\d{1,2})\s*(" + "|".join(MONTH) + r")\.?\s*(1[678]\d\d)"
    result = defaultdict(list)
    for tag, day, mon, year in re.findall(pattern, body):
        try:
            stamp = date(int(year), MONTH.index(mon)+1, int(day)).isoformat()
        except ValueError:
            continue
        for k in tag:
            result[k].append(stamp)
    return result


def extract(path):
    if sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected PDF. Check edition and coordinates before proceeding.")
    data = subprocess.check_output(["pdftotext", "-bbox", "-f", "210", "-l", "650", str(path), "-"])
    pages = list(ElementTree.fromstring(data).findall(".//{*}page"))
    assert len(pages) == 441
    return list(records(pages))


def dated(text):
    return [(dt, k) for k, values in stages(text).items() for dt in values
            if dt.startswith("1673-")]


def audit(path, dest):
    items = extract(path)
    nums = Counter(c for _, _, c, _ in items)
    assert len(items) == 11099 and len(nums) == 11098
    assert set(range(1, 11100)) - set(nums) == {7199} and nums[7299] == 2
    pairs, matches, by_year = 0, [], []
    for page, col, num, body in items:
        s = stages(body)
        if len(s["D"]) == len(s["P"]) == 1:
            pairs += 1
            if s["D"] == s["P"]:
                matches.append((page, num, s["D"][0]))
        for dt, tag in dated(body):
            by_year.append((dt, tag, page, col+1, num))
    # Independent read order of the SAME publication, without the column parser.
    raw = subprocess.check_output(["pdftotext", "-raw", "-f", "210", "-l", "650",
                                   str(path), "-"]).decode()
    eligible = Counter(row[:2] for row in by_year)
    assert Counter(dated(raw)) == eligible
    # All literal 1673s. 28 combined TM dates expand into 56 indicators.
    assert raw.count("1673") == 161 and len(by_year) == 183
    assert sum(1 for _, t in dated(raw) if t == "M") == 28
    assert len(set(by_year)) == len(by_year)
    assert len({r[4] for r in by_year}) == 99
    print(f"{len(items)} numbered entries, {len(nums)} distinct numbers")
    print(f"{pairs} parsed single D/P pairs, same day {matches}")
    print("Date        T  M  S  D  P     T  M  S  D  P (entries | table II)")
    calendar = sorted(set(EXPECTED) | {dt[5:] for dt, k in eligible})
    for md in calendar:
        dt = "1673-" + md
        observed = tuple(eligible[dt, k] for k in STAGES)
        expected = EXPECTED.get(md)
        fmt = lambda nums: " ".join(f"{v:2d}" for v in nums)
        print(dt, fmt(observed), " |", fmt(expected) if expected else "no row",
              "*" if observed != expected else "")
    with open(dest, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("date", "stage", "entry_start_page", "column", "printed_number"))
        w.writerows(sorted(by_year, key=lambda r: (r[0], STAGES.index(r[1]), r[2:])))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 ordres.py catalogue.pdf events.csv")
    audit(*sys.argv[1:])
