"""Deterministic checks of the frozen visibility rule, including artificial cases."""
import hashlib
import itertools
import unittest

import audit22
import corpus
import screen


def fake(code):
    return "".join(f"{i:02}" + (" " + code) * (20 if i < 26 else 15) + "\n"
                   for i in range(1, 27))


class Tests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(screen.parse(fake("75")), ["75"]*515)
        self.assertEqual(screen.parse(fake("U")), ["U"]*515)
        for code in "FRDSU":
            self.assertTrue(code in screen.NO and code not in screen.YES)

    def test_bad_input(self):
        for bad in [fake("0"), fake("74"), fake("100"), fake("X"),
                    fake("80").replace("13 ", "14 ", 1), fake("R")[:-3],
                    fake("F") + "27 U\n", fake("S").replace(" S", " S S", 1)]:
            with self.subTest(bad=bad[:12]):
                with self.assertRaises(ValueError):
                    screen.parse(bad)
                with self.assertRaises(ValueError):
                    audit22.decoder(bad.encode("ascii"), "T")

    def test_capacity(self):
        self.assertEqual(screen.cap([3, 3, 2]), 3)
        self.assertEqual(screen.cap([2]*49), 48)
        self.assertEqual(screen.cap([3]*33), 48)
        for t in ([0]*66, [], [1], [4, 0, 4]):
            self.assertEqual(screen.cap(t), audit22.plafond(t))
        with self.assertRaises(ValueError):
            screen.cap([-1, 1])

    def test_meets_threshold(self):
        self.assertTrue(screen.limits([2]*48, 179)["passed"])
        self.assertFalse(screen.limits([2]*48, 178)["passed"])
        self.assertFalse(screen.limits([1]*95, 383)["passed"])
        self.assertFalse(screen.limits([5]*20, 150)["passed"])
        self.assertFalse(screen.limits([32]*3, 383)["passed"])

    def test_partitions(self):
        for n in range(1, 7):
            for vals in itertools.product(range(4), repeat=n):
                self.assertEqual(screen.cap(vals), audit22.plafond(vals))

    def test_orders(self):
        seq = corpus.all_orders()
        self.assertEqual(set(seq["A"]), set(seq["B"]))
        self.assertNotEqual(seq["A"], seq["B"])
        for a, items in seq.items():
            sha = hashlib.sha256(("\n".join(items)+"\n").encode()).hexdigest()
            self.assertEqual(sha, audit22.PERMUTATIONS[a])

    def test_exposure(self):
        v, n, r, images = corpus.load()
        stats, altv, altn, alti = audit22.population(corpus.HERE.parent)
        self.assertEqual(set(v), set(altv))
        self.assertEqual(set(images), set(alti))
        self.assertEqual(set(r), set(altn))
        self.assertEqual(stats["communs_retires"], 148)
        self.assertEqual(stats["retraits_par_page"], 70)
        # No target page from Vienna maps across Naples page blocks.
        self.assertEqual(len({v[i]["label"] for i in r}), 128)
        self.assertEqual(len({(v[i]["label"], n[i]["label"]) for i in r}), 128)

    def test_diagnostics(self):
        z = screen.describe([("80", "65"), ("F", "85"), ("75", "R"), ("D", "U")])
        self.assertEqual((z["kappa"], z["agreement"], z["both_yes"]), (0, .5, 1))
        self.assertEqual((z["median_cut_gap_points"], z["cut_gap_gt_10"]), (15, 1))
        self.assertIsNone(screen.describe([("R", "R")]*2)["kappa"])

    def test_stability(self):
        z = screen.cluster_sensitivity([(3, 0), (1, 0)], 200)
        self.assertEqual(z["percentile_025_975"], [0, 0])
        z = screen.cluster_sensitivity([(1, 1), (2, 0)], 200)
        self.assertEqual(z["leave_one_page_fraction_min_max"], [0, 1])

    def test_intersection(self):
        _, v, n, images = audit22.population(corpus.HERE.parent)
        votes = {a: {k: 80 for k in images} for a in "AB"}
        ids = list(n)
        for m in ids[:20]:
            votes["A"][v[m]["item"]] = "F"
        for m in ids[20:40]:
            votes["B"][n[m]["item"]] = "R"
        answer = audit22.analyser(v, n, votes)["effectifs"]
        self.assertEqual([answer[a]["paires"] for a in ("A", "B", "AB")], [112, 112, 92])
        self.assertFalse(answer["AB"]["conditions_numeriques"]["paires"])


if __name__ == "__main__":
    unittest.main()
