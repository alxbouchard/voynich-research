"""Wellcome MS.626. Four declared readings of the same letter, never pooled.

Run python3 -B simples.py --check from a checkout. No downloads or image analysis.
"""
import argparse
from collections import Counter, defaultdict
import json
import re

from readings import HERE, Item, read
from score import as_csv, differences, groups, score_series


def addresses(fields, *, expand, side):
    """No look-ahead or access to the body. Missing fields reset the state."""
    prev = None
    for field in fields:
        m = re.fullmatch(r"(\d+)(v?)", field)
        if m:
            prev = m[1] + (m[2] or "r")
        elif field in ("idem", "idemv"):
            if prev and field == "idemv":
                prev = prev[:-1] + "v"
            if not expand:
                yield None
                continue
        else:
            if field != "-":
                raise ValueError(field)
            prev = None
        yield prev if not prev or side else prev[:-1]


def body():
    """Verify the material sequence and the table of opportunities, without index data."""
    a, b = (read("w626_body_" + k) for k in "ab")
    sig = ("mask", "view", "rank", "kind", "column")
    assert [[r[k] for k in sig] for r in a] == [[r[k] for k in sig] for r in b]
    assert sorted({int(r["view"]) for r in a}) == list(range(386, 427))
    order = [(int(r["view"]), int(r["rank"])) for r in a]
    assert order == sorted(set(order))
    rows = read("w626_events")
    count, before = 0, []
    for x, y in zip(a, b):
        if x["kind"] == "image":
            before.append((x["view"], x["rank"]))
        elif x["kind"] == "text":
            r = rows[count]
            count += 1
            assert r["id"] == f"B{count:03}"
            assert (r["view"], r["rank"]) == (x["view"], x["rank"])
            assert (r["incipit_a"], r["incipit_b"]) == (x["hint"], y["hint"])
            relation = "none" if not before else "preceding" if len(before) == 1 else "multiple"
            assert r["link"] == relation
            img = (r["image_view"], r["image_rank"])
            assert img == (before[0] if len(before) == 1 else ("", ""))
            if img[0]:
                assert int(r["view"]) - int(img[0]) in (0, 1)
            before.clear()
        else:
            assert x["kind"] == "none" and not before
    assert not before and len(rows) == count == 43
    return {r["id"]: r for r in rows}, dict(Counter(x["kind"] for x in a))


def folios():
    labels = {}
    for row in read("w626_foliation"):
        number = row["number"]
        assert row["recto"] == number + "r" and row["verso"] == number + "v"
        for offset, side in enumerate(("recto", "verso")):
            view = str(int(row["view"]) + offset)
            assert view not in labels
            labels[view] = row[side]
    assert sorted(map(int, labels)) == list(range(385, 427))
    return labels


def combine():
    """Join the two title-only matches before comparing with the reference field."""
    events, totals = body()
    loc = folios()
    left, right = (read("w626_match_" + k) for k in "ab")
    ta, tb = (read("w626_table_" + k) for k in "ab")
    assert len(ta) == len(tb) == len(left) == len(right) == 40
    rows = []
    for i, (a, b, x, y) in enumerate(zip(ta, tb, left, right), 1):
        assert x["id"] == y["id"] == f"T{i:03}"
        for k in ("crop", "rank", "field"):
            assert a[k] == b[k]
        for m in (x, y):
            assert (m["body"] in events and m["mode"] in {"exact", "variant", "context"}) or (
                not m["body"] and m["mode"] == "unknown")
        key = x["body"] if x["body"] == y["body"] else ""
        event = events.get(key, {})
        rows.append(dict(entry=x["id"], topic_a=a["topic"], topic_b=b["topic"], field=a["field"],
                         match_a=x["body"], match_b=y["body"], key=key,
                         text=loc.get(event.get("view")), image=loc.get(event.get("image_view"))))
    used = Counter(r["key"] for r in rows if r["key"])
    facts = dict(body=totals, image_link=dict(Counter(e["link"] for e in events.values())),
                 unassigned=[r["entry"] for r in rows if not r["key"]],
                 unused_starts=[k for k in events if k not in used],
                 shared_starts=[k for k, n in used.items() if n > 1])
    return rows, facts


def choose(mark, text, image):
    if mark == text:
        return "text"
    if mark == image:
        return "image"
    return "unresolved"


def attribution(rows, mode):
    """Use only certain pairs spanning leaves. Count each physical boundary once."""
    cases = defaultdict(list)
    for row in rows:
        t, i = row["text"], row["image"]
        if not t or not i or t[:-1] == i[:-1]:
            continue
        assert int(i[:-1]) + 1 == int(t[:-1])
        label = choose(row[mode], t[:-1], i[:-1])
        cases[i[:-1] + "/" + t[:-1]].append((row["entry"], label))
    counts = Counter()
    detail = []
    for key, block in cases.items():
        votes = {vote for _, vote in block}
        verdict = next(iter(votes)) if len(votes) == 1 else "unresolved"
        counts[verdict] += 1
        detail.append(dict(boundary=key, entries=[r for r, _ in block], outcome=verdict))
    n = len(detail)
    decision = "insufficient" if n < 6 else "inconclusive"
    for label in ("text", "image"):
        if n >= 6 and counts[label]*5 >= n*4:
            decision = label
    return dict(n=n, groups=detail, counts=dict(counts), decision=decision)


def evaluate():
    rows, facts = combine()
    summary = {"inventory": facts, "versions": {}, "attribution": {}}
    facts["face_separations"] = [r["entry"] for r in rows
                                 if r["image"] and r["image"] != r["text"]]
    facts["explicit"] = sum(r["field"][0].isdigit() for r in rows)
    facts["repeated"] = sum(r["field"].startswith("idem") for r in rows)
    facts["blank"] = sum(r["field"] == "-" for r in rows)
    details = [["version", "first", "last", "kind", "intervals", "correct"]]
    for expand in (False, True):
        for side in (False, True):
            name = ("side" if side else "leaf") + ("_expanded" if expand else "_numeric")
            marks = list(addresses([r["field"] for r in rows], expand=expand, side=side))
            items, good, bad, missing = [], [], [], []
            for r, mark in zip(rows, marks):
                target = r["text"]
                if target and not side:
                    target = target[:-1]
                r[name] = mark
                items.append(Item(r["entry"], mark or "", r["key"], target))
                if target and mark:
                    (good if mark == target else bad).append(r["entry"])
                elif target:
                    missing.append(r["entry"])
            result, errors = score_series(items)
            result["exact"] = dict(matched=len(good), compared=len(good)+len(bad),
                                   wrong=bad, abstain_known=missing)
            result["errors"] = [[items[i].ref, items[j].ref, kind] for i, j, kind in errors]
            summary["versions"][name] = result
            pred = differences(marks)
            for kind, runs in enumerate(groups(differences([i.target for i in items]))):
                for g in runs:
                    details.append([name, items[g[0]].ref, items[g[-1]+1].ref,
                                    "change" if kind else "same", len(g),
                                    int(all(pred[i] == kind for i in g))])
            if not side:
                summary["attribution"][name] = attribution(rows, name)
    outputs = {"simples.csv": as_csv([list(rows[0])] + [list(r.values()) for r in rows]),
               "simples_runs.csv": as_csv(details),
               "simples.json": json.dumps(summary, ensure_ascii=False, indent=2) + "\n"}
    return summary, outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true")
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    results, outputs = evaluate()
    for filename, content in outputs.items():
        path = HERE / filename
        if args.write:
            path.write_bytes(content.encode("utf-8"))
        if args.check and path.read_bytes() != content.encode("utf-8"):
            raise SystemExit("Mismatch: " + filename)
    for name, s in results["versions"].items():
        print(name, s["simple"], s["known"], s["exact"]["matched"], s["exact"]["compared"],
              s["score"], s["decision"])
    if args.check:
        print("All three MS.626 outputs match.")


if __name__ == "__main__":
    main()
