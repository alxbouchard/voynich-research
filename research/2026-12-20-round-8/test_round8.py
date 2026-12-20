"""Unit and integrity checks. Do not measure manuscript flank similarity."""
from collections import Counter
from copy import deepcopy
import csv
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import unittest
from unittest.mock import patch

import decide
import develop
import generate
import inventory
import prepare
import score
import verifier

BASE = Path(__file__).resolve().parent
DATA = BASE.parents[1] / "voynich_20261028/data"


def fixture():
    recs = [
        ["M1", "2", "a", ["qokchdy", "a", "b", "c", "y"]],
        ["T3", "3", "b", ["okcham", "a", "b", "c", "x"]],
    ]
    return recs, deepcopy(recs)


def fake_groups():
    groups = {}
    for arm in generate.FAMILIES:
        reads = []
        for j in range(200):
            row = {k: (a+b)/2 for k, (a,b) in develop.LIMITS.items()}
            for k in ("a_multi","b_multi","lines","same_hand","a_conc2","a_conc3",
                      "b_conc2","b_conc3"):
                row[k] = 1
            val = {"first": .1, "last": -.1}.get(arm, 0)
            row.update(zl=val, it=val, S=val, adequate=1,
                       prediction=j < (160 if arm == "first" else 10))
            reads.append(row)
        groups[arm] = reads
    return groups


class Reader(unittest.TestCase):
    def test_equivalence(self):
        rng = Random(27391)
        units = ("q", "o", "ii", "iii", "ch", "sh", "e", "ee", "eee", "ckh",
                 "cth", "cfh", "cph", "k", "r", "a", "s", "h", "t", "l", "y")
        for _ in range(2000):
            x = "".join(rng.choices(units, k=rng.randint(1,8)))
            for prefix in ("", "o", "qo"):
                self.assertEqual(list(score.units(prefix+x)), verifier._units(prefix+x))
        self.assertEqual(score.strip("qok"), "qok")
        self.assertEqual(score.strip("oko"), "ko")
        self.assertEqual(score.similarity("qokar", "okar"), 0)
        self.assertEqual(score.similarity("kar", "karly"), 1)

    def test_manual(self):
        a,b = fixture()
        got = score.measure((a,b))
        self.assertEqual((got["pairs"],got["types"]), (1,1))
        self.assertEqual(got["S"], .5)
        for row in b:
            row[3][0],row[3][-1] = row[3][-1],row[3][0]
        self.assertEqual(score.measure((a,b))["S"], -.5)

    def test_pilot_does_not_call_similarity(self):
        with patch.object(score, "similarity", side_effect=RuntimeError):
            out = score.measure(fixture(), evaluate=False)
            self.assertNotIn("S", out)
            self.assertEqual(out["pairs"],1)

    def test_drop_gap_and_ambiguity(self):
        for mode in (0,1,2,3):
            a,b = fixture()
            if mode == 0:
                b[0][3][0] = None
            elif mode == 1:
                b[0][3] *= 2
            elif mode == 2:
                a[0][0] = a[1][0]
                b[0][0] = b[1][0]
            else:
                for row in a+b:
                    row[3][1:4] = list(score.DROP)
            self.assertEqual(score.measure((a,b),evaluate=False)["pairs"], 0)
            with self.assertRaises(ArithmeticError):
                score.measure((a,b))


class Gate(unittest.TestCase):
    def test_control_limits_inclusive(self):
        groups = fake_groups()
        self.assertTrue(decide.decide(groups)["passed"])
        groups["first"][159]["prediction"] = False
        self.assertEqual(decide.decide(groups)["reasons"],["low_sensitivity"])
        groups["last"][10]["prediction"] = True
        self.assertIn("last_false_positives",decide.decide(groups)["reasons"])

    def test_stop_without_real_data(self):
        with patch.object(decide, "read_raw", side_effect=RuntimeError):
            out = decide.real_if_passed({"passed":False}, {}, Path("unused"))
            self.assertFalse(out["scored"])

    def test_bad_support_and_realism(self):
        groups = fake_groups()
        for row in groups["formula"][:21]:
            row["adequate"] = 0
        for row in groups["independent"]:
            row["a_length"] = 7
        self.assertCountEqual(decide.decide(groups)["reasons"],
                              ["formula_realism", "independent_realism"])

    def test_rank_and_direction(self):
        groups = {k: [{"S": (j - 56)/1000} for j in reversed(range(100))]
                  for k in generate.FAMILIES}
        self.assertEqual(develop.threshold(groups)[1], .04)
        groups = fake_groups()
        for row in groups["last"]:
            row["it"] = .004
        self.assertEqual(decide.decide(groups)["reasons"],["last_direction"])

    def test_classify(self):
        stats = decide.decide(fake_groups())["families"]
        manuscript = dict(zl=.1,it=.1,S=.1,adequate=1)
        omissions = {"M": dict(S=.02,adequate=1)}
        def label():
            return decide.classify(stats,.05,manuscript,omissions)["decision"]
        self.assertIn("favours",label())
        omissions["M"]["adequate"] = 0
        self.assertEqual(label(),"undecided")
        manuscript.update(zl=0,it=0,S=0)
        self.assertIn("reject",label())
        manuscript.update(it=.1)
        self.assertEqual(label(),"undecided")

    def test_limits(self):
        self.assertAlmostEqual(decide.quantile([0.,1.],.975),.975)
        self.assertAlmostEqual(decide.wilson(0,200)[1],.018845326377,places=8)


class Generate(unittest.TestCase):
    def test_four_variants(self):
        class Dummy:
            def __call__(self, rng):
                return "z"
        layout = [["M1","2"],["M2","2"]]
        base = [["ka","lo","ar","ol","am"],["sh","ey","a","i","n"]]
        previous = [[(0,0),(1,0)]]
        for family in generate.FAMILIES:
            book = deepcopy(base)
            with patch.object(generate,"change", return_value="changed"):
                generate.reuse(book,previous,family,layout,{"2i":Dummy()},{},{},234)
            expected = dict(first=["changed","lo","ar","ol","n"],
                            independent=["sh","lo","ar","ol","n"],
                            last=["ka","lo","ar","changed","n"],
                            formula=["sh","z","z","z","n"])
            self.assertEqual(book[1],expected[family])

    def test_nonoverlap(self):
        lines = [["o"]*12 for _ in range(500)]
        layout = [[str(k%15), str(k%3)] for k in range(len(lines))]
        groups = generate.schedule(lines,layout,123981,generate.DEFAULTS)
        self.assertGreater(len(groups), 10)
        blocks = [p for group in groups for p in group]
        count = Counter((i,j+k) for i,j in blocks for k in range(4))
        self.assertEqual(max(count.values()),1)

    @unittest.skipUnless((DATA / "ZL3b-n.txt").exists(),"Needs archived transcriptions")
    def test_rebuild(self):
        self.assertEqual(sha256(prepare.render(DATA)).hexdigest(), generate.PROFILE_SHA256)
        with (BASE / "inventory.csv").open() as f:
            rows = list(csv.DictReader(f))
        eligible = [r for r in rows if r["exemple_etude_107"] != "oui"]
        self.assertEqual((len(rows), len(eligible)), (44,43))
        self.assertEqual(len({r["triplet"] for r in eligible}),33)
        self.assertEqual(develop.shape_from_sources(DATA),
                         json.loads((BASE / "pilots/pilot2/settings.json").read_bytes())["shape"])

    def test_defaults(self):
        self.assertEqual(generate.DEFAULTS,
            json.loads((BASE / "pilots/pilot2/settings.json").read_bytes())["settings"])


if __name__ == "__main__":
    unittest.main()
