"""Checks for the retrospective frame inspection. It cannot amend the primary result."""
from collections import Counter
from itertools import product
import unittest

from breakdown import ceiling
from corpus import HERE, read
from edges import frame


def pair(k, jac, nap):
    return dict(subject=str(k), jac="j"+str(k), nap="n"+str(k),
                jac_ok=str(int(jac)), nap_ok=str(int(nap)), both_pair=str(int(jac and nap)))


class FrameTests(unittest.TestCase):
    def test_two_interrupted_drawings_can_only_restore_one_pair(self):
        p = [pair(1, False, False)]
        self.assertEqual(ceiling(p, {"j1"}), [])
        self.assertEqual(ceiling(p, {"n1"}), [])
        self.assertEqual(ceiling(p, {"n1", "j1"}), [1])

    def test_conditional_against_direct_recount(self):
        pairs = [pair(i, *flags) for i, flags in enumerate(product((True, False), repeat=2))]
        images = [p[k] for p in pairs for k in ("jac", "nap")]
        for mask in product((True, False), repeat=len(images)):
            restored = {item for item, include in zip(images, mask) if include}
            final = [p for p in pairs if (p["nap_ok"] == "1" or p["nap"] in restored)
                     and (p["jac_ok"] == "1" or p["jac"] in restored)]
            expected = [int(p["subject"]) for p in final if p["both_pair"] == "0"]
            self.assertEqual(ceiling(pairs, restored), expected)

    def test_sampling_and_reader_orders(self):
        rows, strata, orders = frame()
        self.assertEqual(len(rows), 264)
        self.assertNotEqual(orders["C"], orders["D"])
        for seq in orders.values():
            self.assertEqual(len(seq), 54)
            self.assertEqual(set(seq), set(strata))
        for label in ("RR", "YY"):
            keys = [k for k, group in strata.items() if group == label]
            self.assertEqual(Counter(rows[k]["book"] for k in keys), {"jac": 19, "nap": 8})
            for k in keys:
                if label == "RR":
                    self.assertEqual((rows[k]["A"], rows[k]["B"]), ("R", "R"))
                else:
                    self.assertEqual(rows[k]["usable"], "1")

    def test_all_54_codes_and_counterfactual(self):
        rows, strata, orders = frame()
        records = read(HERE / "results/frames.csv")
        self.assertEqual({r["item"]: r["stratum"] for r in records}, strata)
        self.assertEqual(len(records), 54)
        for a, order in orders.items():
            ratings = read(HERE / "data" / f"frame_{a}.csv")
            self.assertEqual(len(ratings), len(order))
            for r in records:
                pos = int(r[a+"_id"])-1
                self.assertEqual(order[pos], r["item"])
                self.assertEqual(r[a], ratings[pos]["code"])
        both = {r["item"] for r in records if r["C"] == r["D"] == "E"}
        self.assertEqual(Counter(strata[k] for k in both), {"RR": 12})
        self.assertEqual(len({rows[k]["subject"] for k in both}), 11)
        pairs = read(HERE / "results/pairs.csv")
        self.assertEqual(ceiling(pairs, both), [59, 269, 271, 295, 356, 393, 576, 618])
        self.assertEqual(sum(p["both_pair"] == "1" for p in pairs), 81)


if __name__ == "__main__":
    unittest.main()
