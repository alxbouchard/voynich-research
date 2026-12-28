"""Check every image, subject and page count using the independent audit."""
from pathlib import Path

from audit22 import analyser, decoder, permutation, population
from corpus import HERE, READERS, check, read
import json


def run():
    summary, jac, nap, pictures = population(HERE.parent)
    scans = read(HERE / "results/images.csv")
    pairs = read(HERE / "results/pairs.csv")
    pages = read(HERE / "results/pages.csv")
    result = json.loads((HERE / "results/screen.json").read_text(encoding="utf-8"))
    vv = {}
    for a in READERS:
        raw = (HERE / "data" / f"votes_{a}.txt").read_bytes()
        vv[a] = dict(zip(permutation(pictures, a), decoder(raw, a)))
    audit = analyser(jac, nap, vv)

    def valid(item, readers):
        return all(isinstance(vv[a][item], int) for a in readers)

    check(len(scans) == len(pictures) and {r["item"] for r in scans} == set(pictures), "Scans")
    for r in scans:
        i = r["item"]
        check(all(str(vv[a][i]) == r[a] for a in READERS), "Codes")
        check(valid(i, READERS) == int(r["usable"]), "Visibility")
        check(r["subject"] == pictures[i]["match"], "Subject")
    check(len(pairs) == len(nap) and {r["subject"] for r in pairs} == set(nap), "Pairs")
    for r in pairs:
        k = r["subject"]
        v, n = jac[k]["item"], nap[k]["item"]
        check((r["jac"], r["nap"]) == (v, n), "Pair identity")
        for c, readers in [("A", "A"), ("B", "B"), ("both", "AB")]:
            check(int(r[c+"_pair"]) == (valid(v, readers) and valid(n, readers)), "Pair flags")
    ref = audit["pages_nap"]
    check(len(pages) == len(ref) and {r["nap_page"] for r in pages} == set(ref), "Page blocks")
    for r in pages:
        p = ref[r["nap_page"]]
        check([int(r[k]) for k in ("available", "A_pair", "B_pair", "both_pair")] ==
              [p[x] for x in ("cibles", "A", "B", "AB")], "Page totals")
    for c, readers in [("A", "A"), ("B", "B"), ("both", "AB")]:
        a = audit["effectifs"][readers]
        z = result["visibility"][c]
        for x, y in [("paires", "pairs"), ("pages_positives", "pages"),
                     ("jac", "usable_vienna"), ("plafond_par_groupe", "max_per_arm")]:
            check(a[x] == z[y], "Unmatched " + y)
        check(all(a["conditions_numeriques"].values()) == z["passed"], "Decision")
    print(f"Two computations agree on {len(scans)} images, {len(pairs)} pairs, "
          f"{len(pages)} page blocks and the visibility decision.")


if __name__ == "__main__":
    run()
