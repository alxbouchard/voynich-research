"""Build an offline, text-only reader from the two pinned ASCII sources."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import csv
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from corpus import FILES, records, check


def load_csv(ed, tag):
    with (HERE / "results" / "observed" / (ed+"_"+tag+".csv")).open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def assemble(ed, folder):
    lines = {a.loc: a for a in records(folder, ed)}
    candidates = defaultdict(list)
    for c in load_csv(ed, "candidates"):
        candidates[c["locus"]].append(int(c["after"]))
    rows = {}
    for r in load_csv(ed, "lines"):
        loc = r["locus"]
        a = lines[loc]
        truth = int(r["actual_after"])
        check(a.edges.count("D") == 1 and a.edges[truth-1] == "D", loc)
        check(int(r["source_row"]) == a.row and truth in candidates[loc], loc)
        check(all(e in [".", ",", "D"] for e in a.edges), loc)
        rows[loc] = dict(w=a.words, s="".join(a.edges).replace("D", "."),
                         j=candidates[loc], t=truth,
                         r=[int(r[m+"_after"]) for m in "DBLH"],
                         file=a.row, sheet=a.sheet)
    return rows


def render(data, target):
    bank = {ed: assemble(ed, data) for ed in FILES}
    expected = json.loads((HERE / "results/observed/location.json").read_text("ascii"))
    for ed, cases in bank.items():
        other = bank["IT" if ed == "ZL" else "ZL"]
        for addr, item in cases.items():
            b = other.get(addr)
            item["shared"] = bool(b and b["j"] == item["j"] and b["t"] == item["t"]
                                  and len(b["w"]) == len(item["w"]))
        for key, subset in [("primary", list(cases.values())),
                            ("same_candidates", [z for z in cases.values() if z["shared"]])]:
            ref = expected[ed]["primary"] if key == "primary" else expected[ed]["sensitivity"][key]
            check(len(subset) == ref["lines"] and all(
                sum(z["t"] == z["r"][i] for z in subset) == ref[m]["hits"]
                for i, m in enumerate("DBLH")), ed+" "+key)
    source = (HERE / "reader.html.in").read_text(encoding="utf-8")
    serial = json.dumps(bank, ensure_ascii=True, separators=(",", ":"))
    check(not any(c in serial for c in "<>&"), "Unsafe embedded characters")
    check(source.count("@@TRIALS@@") == 1 and source.count("@@CSP@@") == 1, "Missing payload")
    import base64
    script = source.split("<script>")[1].split("</script>")[0]
    check(script.isascii(), "Keep the script ASCII")
    policy = base64.b64encode(sha256(script.encode("ascii")).digest()).decode("ascii")
    text = source.replace("@@TRIALS@@", serial).replace("@@CSP@@", policy)
    output = text.encode("ascii", errors="xmlcharrefreplace")
    with target.open("xb") as f:
        f.write(output)
    print("Offline ASCII reader", len(output), "bytes", sha256(output).hexdigest())


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path, help="new HTML file outside the study folder")
    args = parser.parse_args()
    render(args.data, args.output)
