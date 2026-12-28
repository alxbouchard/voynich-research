"""Failure demonstration after scoring. Swap actual IDs inside a known page.

This is a counterexample to interpreting page accuracy as identification.
It is not a new blind test. The deliberately false answer uses the true pages.
"""
import argparse
from collections import Counter, defaultdict
from json import dumps
from math import factorial, prod

from readings import HERE, veterinary
from score import as_csv, score_series


def counterexample():
    items = veterinary("w7022")
    groups = defaultdict(list)
    for x in items:
        if x.target is not None:
            groups[x.target].append(x)
    sizes = Counter(map(len, groups.values()))
    alternate = {}
    for subset in groups.values():
        for x, y in zip(subset, subset[1:] + subset[:1]):
            alternate[x.ref] = y
    assert len({x.key for x in alternate.values()}) == len(alternate)
    wrong = [x._replace(key=alternate[x.ref].key, target=alternate[x.ref].target)
             if x.ref in alternate else x for x in items]
    assert [x.target for x in wrong] == [x.target for x in items]
    assert sorted(x.key for x in wrong) == sorted(x.key for x in items)
    original, errors = score_series(items, resample=False)
    changed, false_errors = score_series(wrong, resample=False)
    assert changed == original and errors == false_errors
    cases = [("entry", "reference", "true_chapter", "false_assignment", "view",
              "group_size", "identity_correct", "page_preserved")]
    for x, y in zip(items, wrong):
        if x.target is None:
            cases.append((x.ref, x.raw, x.key, "", "", "", "", ""))
            continue
        cases.append((x.ref, x.raw, x.key, y.key, y.target, len(groups[x.target]),
                      int(x.key == y.key), int(x.target == y.target)))
    result = dict(
        book="Wellcome MS.7022",
        method="Rotate by one within the known openings on each face. Leave unknowns unscored.",
        scope="Illustration using true destinations. No new recognition experiment.",
        n_known=len(alternate),
        n_observed_faces=len(groups),
        group_sizes={str(k): v for k, v in sorted(sizes.items())},
        possible_assignments=prod(factorial(len(g)) for g in groups.values()),
        mutable=sum(k*v for k, v in sizes.items() if k > 1),
        fixed_singletons=sizes[1],
        identities_wrong=sum(x.key != y.key for x, y in zip(items, wrong)),
        pages_changed=sum(x.target != y.target for x, y in zip(items, wrong)),
        expected_correct_in_mutable_under_uniform_permutation=len(groups) - sizes[1],
        original_score=original["score"],
        altered_score=changed["score"],
        original_pairs=original["pairs"],
        altered_pairs=changed["pairs"],
    )
    return result, {"identity.csv": as_csv(cases), "identity.json": dumps(result, indent=2) + "\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--check", action="store_true")
    opts.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result, files = counterexample()
    for name, content in files.items():
        path = HERE / name
        if args.write:
            path.write_bytes(content.encode("utf-8"))
        if args.check and path.read_bytes() != content.encode("utf-8"):
            raise SystemExit("Mismatch: " + name)
    print(result)
