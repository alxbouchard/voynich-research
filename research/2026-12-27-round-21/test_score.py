"""Offline regression checks for the frozen rule and its edge cases."""
import csv
from fractions import Fraction
import json
from math import comb
from urllib.parse import urlsplit
import unittest

from readings import HERE, Item, cambridge, english, florence, read, simple, veterinary
from score import (balanced, blocks, counts, differences, groups, pair_counts,
                   reference, score_series, shuffled_differences)
from pavia import comparison, decision, pavia_views


class ScoringRules(unittest.TestCase):
    def test_two_sides_of_one_start(self):
        runs = groups(differences("AABCC"))
        self.assertEqual(runs, [[[0], [3]], [[1, 2]]])
        self.assertEqual(counts(differences("AABBB"), runs), (2, 0))
        self.assertEqual(balanced(differences("AABBB"), runs), Fraction(1, 2))
        self.assertEqual(balanced(differences("AABCC"), runs), 1)

    def test_long_chain_is_one_case(self):
        self.assertEqual(groups(differences("ABCDE"))[1], [[0, 1, 2, 3]])
        self.assertIsNone(balanced([1] * 4, groups([1] * 4)))

    def test_all_distinct_targets_have_no_power(self):
        xs = [Item(str(i), str(i), str(i), str(i)) for i in range(100)]
        result, _ = score_series(xs)
        self.assertEqual(result["decision"], "insufficient")
        self.assertIsNone(result["pairs"]["recall"])
        self.assertIsNone(result["pairs"]["precision"])

    def test_abstentions_are_not_correct(self):
        truth = ["s", "s", "s", "v"]
        marks = ["x", None, "x", "x"]
        self.assertEqual(counts(differences(marks), groups(differences(truth))), (0, 0))
        p, _ = pair_counts(marks, truth)
        self.assertEqual([p[k] for k in ("same", "matched", "miss_abstain", "false_merge")],
                         [3, 1, 2, 2])

    def test_a_gap_never_bridges_neighbors(self):
        truth = ["p", "p", None, "p", "p"]
        self.assertEqual(groups(differences(truth)), [[[0], [3]], []])
        p, _ = pair_counts(["1"] * 5, truth)
        self.assertEqual((p["unknown_target"], p["verifiable"]), (4, 6))

    def test_repeated_marks_and_multiple_addresses(self):
        for raw in ("", "?", "-", "5+6", "9r+?", "149?", "ibidem", "0.2"):
            self.assertIsNone(simple(raw))
        self.assertEqual(differences([simple(i) for i in ("49r", "49v", "49v")]), [1, 0])
        ms = [None, None, "5", "5", "8", "5", "5", "5", None]
        self.assertEqual(blocks(ms), [None, None, 2, 1, 3, None])
        self.assertEqual(shuffled_differences(blocks(ms)), differences(ms))

    def test_regular_blocks_make_all_rotations_tie(self):
        x = "AABBCCDD"
        out = reference(x, groups(differences(x)))
        self.assertEqual((out["rotation_fraction"], out["shuffle_corrected"]), (1, 1))

    def test_renaming_without_moving_a_mark_cannot_change_the_score(self):
        # Group structure cannot by itself identify a numeral or its destination.
        for xs in (veterinary("w7022"), english("w213"), english("w1825"), florence()):
            values = sorted({x.raw for x in xs if simple(x.raw)})
            rename = {k: str(5000 - i) for i, k in enumerate(values)}
            ys = [Item(str(i), rename.get(x.raw, "?"), "unrelated", x.target)
                  for i, x in enumerate(xs)]
            self.assertEqual(score_series(xs, resample=False), score_series(ys, resample=False))


class CorpusChecks(unittest.TestCase):
    def test_readable_books(self):
        for name, xs, expected in (
                ("W7022", veterinary("w7022"), (81, 80, 80, 51/52, 61, 61, 61)),
                ("W213", english("w213"), (91, 91, 85, 52/64, 49, 50, 55)),
                ("W1825", english("w1825"), (73, 72, 73, 1, 33, 33, 33))):
            res, _ = score_series(xs, resample=False)
            observed = tuple(res[k] for k in ("entries", "known", "simple", "score"))
            observed += tuple(res["pairs"][k] for k in ("matched", "predicted_same", "same"))
            self.assertEqual(observed, expected, name)
        self.assertLess(51/64, .8)

    def test_chapters_are_not_pages(self):
        xs = veterinary("w7022", use_chapters=True)
        self.assertEqual(len(set(x.raw for x in xs)), 81)
        res, _ = score_series(xs, resample=False)
        self.assertEqual(res["adjacent"]["changes_invented"], 42)
        self.assertEqual((res["score"], res["pairs"]["false_split"]), (0.5, 61))

    def test_split_title(self):
        xs = [x for x in english("w213") if x.ref in ("T088", "T089", "T090")]
        self.assertEqual([(x.raw, x.target) for x in xs],
                         [("135", "71L"), ("136", "71L"), ("136", "71R")])
        self.assertEqual(differences([x.raw for x in xs]), [1, 0])
        self.assertEqual(differences([x.target for x in xs]), [0, 1])

    def test_inversion_retained(self):
        xs = english("w1825")[65:69]
        self.assertEqual([x.key for x in xs], ["B106", "B108", "B107", "B109"])
        self.assertEqual([x.target for x in xs], ["100U", "101U"] * 2)
        self.assertEqual(pair_counts([x.raw for x in xs], [x.target for x in xs])[0]["matched"], 2)

    def test_leaf_turns_and_duplicates(self):
        self.assertEqual([r["next"] for r in read("w702_turns") if r["status"] == "yes"],
                         ["80", "30", "64"])
        xs = veterinary("w702")
        res, _ = score_series(xs, ordered=False)
        self.assertEqual((len(xs), res["known"], res["minimum_missing"]), (59, 51, ["targets_90"]))
        self.assertEqual([(x.key, x.target) for x in xs if x.key in ("57", "1011", "22")],
                         [("57", "29"), ("1011", "48"), ("22", "16")])

    def test_trinity_lists(self):
        t = cambridge()
        c = t["O.1.9"]
        self.assertEqual((c["earlier"], c["later"]), ([0, 60], [30, 30]))
        self.assertEqual(c["distinct_checked"], ["128", "155", "157", "159", "9"])
        self.assertEqual((c["thematic"], c["lexical"]), (4, 3))
        self.assertEqual(t["O.2.5"]["adjacent_repeats"], [("149", "167", "168")])

    def test_other_herb_tables(self):
        entries = read("w551")
        p, _ = pair_counts([r["chapter"] for r in entries], [r["body_view"] for r in entries])
        self.assertEqual(p["false_split"], comb(8, 2))
        self.assertEqual(p["matched"], 0)
        self.assertEqual([sum(int(r[k]) for r in read("w458"))
                          for k in ("entries", "numeric_addresses")], [77, 0])

    def test_no_florence_repairs(self):
        result, errors = score_series(florence(), resample=False)
        self.assertEqual(result["minimum_missing"], ["targets_90", "marks_90"])
        wrong = [(i, j) for i, j, e in errors if e != "abstain"]
        self.assertEqual(len(wrong), 5)
        self.assertTrue(all(3 in p for p in wrong))  # zero-based 3 is I013

    def test_pavia_disagreement_and_threshold(self):
        lookup = pavia_views()
        self.assertNotIn("46", lookup)
        self.assertNotIn("54", lookup)
        res, _ = comparison(florence(), lookup)
        self.assertEqual((res["common"], res["specificity"]), (67, "inconclusive"))
        u = res["disagree_runs"]["unexposed_Pavia"]
        self.assertEqual((u["total"], u["Florence"], u["Pavia"], u["abstain"]), (6, 3, 1, 2))
        self.assertEqual(decision(dict(u, Florence=4, abstain=1)), "inconclusive")
        self.assertEqual(decision(dict(u, Florence=5, abstain=0)), "Florence")
        self.assertEqual(decision(dict(u, change_only_Pavia=0)), "insufficient")

    def test_sources_cover_all_numeric_views(self):
        with (HERE / "sources.csv").open(encoding="utf8", newline="") as fp:
            rows = list(csv.DictReader(fp))
        self.assertEqual(len({r["file"] for r in rows}), len(rows))
        self.assertTrue(all(urlsplit(r["url"]).scheme == "https" for r in rows))
        for r in rows:
            self.assertRegex(r["sha256"], r"^[0-9a-f]{64}$")
        views = {(r["collection"], r["view_or_index"]) for r in rows}
        for book in ("w213", "w1825", "w7022", "w702"):
            for row in read(book + "_table") + read(book + "_body"):
                self.assertIn((book.upper(), row["view"]), views)
        for entry in florence():
            self.assertIn(("Florence", str(int(entry.ref[1:]))), views)
            if entry.target:
                self.assertIn(("Florence", entry.target), views)
        for row in read("pavia_a") + read("pavia_b"):
            self.assertIn(("Pavia", row["view"]), views)


if __name__ == "__main__":
    unittest.main()
